"""Database leases and artifact publication. Only a bounded request crosses the offline socket."""
import asyncio
import base64
from hashlib import sha256
import json
import signal
import re
from uuid import uuid4

import httpx

from durable_worker import (DurableWorker, WorkerStore, WorkerRPC, WorkerUnavailable,
                            JobCommitted, JobFailure, JobOutcomeUnknown)
from local_run_worker import connection
from neural_media import NeuralCommand, registry

SOCKET="/run/thinkframe/neural/generator.sock"


class NeuralRPC(WorkerRPC):
    _names=WorkerRPC._names | {"claim_neural_job","neural_context","publish_neural"}


async def healthy_routes():
    # The disconnected generator must independently acknowledge its pinned
    # device and inventory before the broker advertises any availability.
    routes=registry()
    async with asyncio.timeout(2):
        reader,writer=await asyncio.open_unix_connection(SOCKET)
        try:
            writer.write(bytes(4))
            await writer.drain()
            status=json.loads(await reader.readline())
        finally:
            writer.close()
    import os
    if status["registry"]!=os.environ["THINKFRAME_NEURAL_REGISTRY_SHA256"]:
        return []
    return [r for r in routes if r.device==status["device"] and r.digest in status["mounted"]]


class Store(WorkerStore):
    async def claim(self,worker,lease_seconds,kinds):
        try:
            routes=await healthy_routes()
            if not routes or kinds!=("neural_media",):
                raise ValueError()
        except (ValueError,OSError,RecursionError,KeyError,TypeError):
            raise WorkerUnavailable("No authorized deployments") from None
        job=await self._job("claim_neural_job",{"p_worker":str(worker),"p_lease_seconds":lease_seconds,
                                                "p_routes":[r.model_dump() for r in routes]})
        if job and (job.kind!="neural_media" or job.state!="running" or job.id!=job.resource_id
                or job.fence<1 or job.cancel_requested or job.effect_started or not job.lease_until
                or job.lease_until>job.deadline or job.result is not None or not 1<=job.attempt<=job.max_attempts
                or not any(str(job.workspace_id)==r.workspace for r in routes)):
            raise WorkerUnavailable("Invalid neural claim")
        return job


async def generate(payload):
    async with asyncio.timeout(240):
        reader,writer=await asyncio.open_unix_connection(SOCKET)
        try:
            writer.write(len(payload).to_bytes(4,"big")+payload)
            await writer.drain()
            size=int.from_bytes(await reader.readexactly(4),"big")
            if size==1:
                raise JobFailure("DEVICE_BUSY",retryable=True)
            if not 44<=size<=524288:
                raise JobFailure("GENERATION_UNAVAILABLE")
            return await reader.readexactly(size)
        finally:
            writer.close()


async def vision_input(client, job, source):
    path=source["path"]
    if not re.fullmatch(str(job.workspace_id)+"/"+str(job.actor_id)+r"/[0-9a-f-]{36}\.(png|jpg|webp|bmp|mp4|webm|mov|wav|mp3|aiff)",path):
        raise JobFailure("MEDIA_SCOPE_CHANGED")
    data=bytearray()
    async with asyncio.timeout(15),client.stream("GET","/storage/v1/object/authenticated/thinkframe-media/"+path,
            headers={"Accept-Encoding":"identity","Cache-Control":"no-cache"}) as response:
        if (response.status_code!=200 or response.headers.get("content-type","").split(";")[0]!=source["mime"]
                or response.headers.get("content-encoding","identity")!="identity"):
            raise JobFailure("MEDIA_SOURCE_UNAVAILABLE")
        async for chunk in response.aiter_raw():
            if len(data)+len(chunk)>4194304:
                raise JobFailure("MEDIA_FILE_LIMIT")
            data.extend(chunk)
    if len(data)!=source["size"]:
        raise JobFailure("MEDIA_SCOPE_CHANGED")
    return {"token":source["token"],"mime":source["mime"],"sha256":sha256(data).hexdigest(),
            "data":base64.b64encode(data).decode("ascii")}


def handler(rpc,worker,client):
    async def run(job):
        binding=Store.binding(job,worker)
        async def current():
            source=json.loads(await rpc("neural_context",binding))
            if not source or source.pop("actor_id")!=str(job.actor_id):
                raise JobFailure("MEDIA_SCOPE_CHANGED")
            media=source.pop("source",None)
            source["source"]=media["token"] if media else None
            cmd=NeuralCommand(operation="neural_media",action="submit",consent=True,**source)
            if cmd.id!=job.id or cmd.workspace_id!=job.workspace_id or cmd.route not in registry():
                raise JobFailure("MODEL_SCOPE_CHANGED")
            return cmd,media
        try:
            cmd,media=await current()
            payload=cmd.model_dump(include={"prompt","seed","route"})
            if media:
                payload["vision"]=await vision_input(client,job,media)
                if (cmd,media)!=await current():
                    raise JobFailure("MEDIA_SCOPE_CHANGED")
            raw=await generate(json.dumps(payload,ensure_ascii=False).encode())
            if (cmd,media)!=await current():
                raise JobFailure("MEDIA_SCOPE_CHANGED")
        except (OSError,httpx.HTTPError,TimeoutError,asyncio.IncompleteReadError,WorkerUnavailable):
            raise JobFailure("GENERATOR_INTERRUPTED",retryable=True) from None
        try:
            status=json.loads(await rpc("publish_neural",{**binding,"p_route":cmd.route.model_dump(),
                "p_input":payload["vision"]["sha256"] if media else None,
                "p_bytes":base64.b64encode(raw).decode(),"p_sha":sha256(raw).hexdigest()}))
        except (WorkerUnavailable,ValueError):
            raise JobOutcomeUnknown() from None
        if status not in ("SUCCEEDED","CANCELLED","FAILED"):
            raise JobOutcomeUnknown()
        raise JobCommitted()
    return run


async def main():
    if not registry():
        raise RuntimeError("No approved neural inventory")
    origin,key=connection()
    worker=uuid4()
    stop=asyncio.Event()
    for sig in (signal.SIGINT,signal.SIGTERM):
        asyncio.get_running_loop().add_signal_handler(sig,stop.set)
    async with httpx.AsyncClient(base_url=origin,headers={"apikey":key,"Authorization":"Bearer "+key},
                                 trust_env=False,follow_redirects=False,timeout=10) as client:
        rpc=NeuralRPC(client)
        await DurableWorker(Store(rpc),{"neural_media":handler(rpc,worker,client)},lease_seconds=30,worker_id=worker).serve(stop)


if __name__=="__main__":
    asyncio.run(main())
