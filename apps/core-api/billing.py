"""Workspace-owned internal invoicing. No external collection transport."""
import asyncio
import os
from typing import Annotated, Literal, Protocol
from uuid import UUID

import httpx
from fastapi import HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator

from offline_api import Bearer, rpc
from workspaces import require_workspace_admin
from workspace_entitlements import install_entitlements


class Strict(BaseModel):
    model_config=ConfigDict(extra="forbid")


class Change(Strict):
    id: UUID
    revision: int = Field(strict=True,ge=0,le=2147483646)
    consent: StrictBool

    @model_validator(mode="after")
    def accepted(self):
        if not self.consent:
            raise ValueError("Explicit owner consent required")
        return self


class Subscribe(Change):
    action: Literal["subscribe"]
    quote_id: UUID
    tax_label: str = Field(min_length=1,max_length=80,pattern=r"^[^\x00-\x1f\x7f]+$")
    tax_bps: int = Field(strict=True,ge=0,le=10000)
    rate_minor: int = Field(strict=True,ge=0,le=100000000)


class Cancel(Change):
    action: Literal["cancel"]


class Draft(Change):
    action: Literal["draft"]
    document_id: UUID


class Review(Change):
    action: Literal["issue","void"]
    invoice_id: UUID


class Command(Strict):
    workspace_id: UUID
    change: Annotated[Subscribe|Cancel|Draft|Review,Field(discriminator="action")] | None = None


class PaymentAdapter(Protocol):
    """No implementation may assume settlement from invoice issuance."""
    def authorize(self,workspace:UUID,invoice:UUID,currency:str,amount_minor:int,idempotency_id:UUID) -> None: ...


class PaymentsDisabled:
    def authorize(self,workspace,invoice,currency,amount_minor,idempotency_id):
        raise PermissionError("External payment processing disabled")


processor:PaymentAdapter=PaymentsDisabled()


def invoice_totals(terms):
    usage=(int(terms["statement"]["total_tokens"])*terms["rate_minor"]+500000)//1000000
    seats=terms["unit_minor"]*terms["seats"]
    tax=((seats+usage)*terms["tax_bps"]+5000)//10000
    return dict(usage_minor=str(usage),seat_minor=str(seats),tax_minor=str(tax),total_minor=str(seats+usage+tax))


def present(report,workspace,actor,writes):
    if (report.get("workspace_id")!=workspace or report.get("actor_id")!=str(actor)
            or report.get("payments_enabled") is not False):
        raise ValueError()
    editable=report["can_edit"] and writes
    report["can_edit"]=editable
    actions=[]
    def offer(label,operation,**fields):
        if editable:
            actions.append({"label":label,"change":{"action":operation,**fields}})
    current=report["current_plan"]
    if current:
        offer("Cancel internal plan and revoke invoicing","cancel")
    if report["reporting"]:
        for plan in report["plans"]:
            if plan["seats"]>=report["members"]:
                offer(f'Use {plan["name"]} · {plan["seats"]} seats × {plan["unit_minor"]} {plan["currency"]} minor units',
                      "subscribe",quote_id=plan["id"])
    if report["entitled"]:
        for period in report["periods"]:
            offer(f'Draft {period["month"]} · {period["tokens"]} verified tokens',"draft",document_id=period["id"])
    for row in report["invoices"]:
        terms=row["snapshot"]
        if (row["workspace_id"]!=workspace or terms["kind"]!="internal_invoice" or terms["amount_due_minor"]!=0
             or terms["statement"]["cost_status"]!="zero_verified" or terms["month"]!=terms["statement"]["month"]
             or any(terms[k]!=v for k,v in invoice_totals(terms).items())):
            raise ValueError()
        title=f'{terms["month"]} · {terms["total_minor"]} {terms["currency"]} minor units · {row["id"]}'
        if row["state"]=="draft" and report["entitled"] and current["revision"]==row["plan_revision"]:
            offer("Issue internal invoice "+title,"issue",invoice_id=row["id"])
        if row["state"] in ("issued","draft"):
            offer("Void "+title,"void",invoice_id=row["id"])
    report["actions"]=actions
    return report


def install_billing(app,credentials,authenticated_user,client):
    install_entitlements(app,credentials,authenticated_user,client)

    @app.post("/v1/billing")
    async def billing(body:Command,authorization:Bearer,response:Response):
        response.headers["Cache-Control"]="private, no-store"
        if os.getenv("PYTHON_USAGE_READS_ENABLED")!="true":
            raise HTTPException(404,"Billing unavailable")
        writes=all(os.getenv(k)=="true" for k in ("THINKFRAME_STATEMENT_WRITES","THINKFRAME_BILLING_WRITES"))
        if body.change and not writes:
            raise HTTPException(403,"Read only")
        origin,headers=credentials(authorization)
        try:
            async with asyncio.timeout(10),client(origin) as upstream:
                actor=await authenticated_user(upstream,headers)
                await require_workspace_admin(upstream,headers,body.workspace_id,actor)
                workspace=str(body.workspace_id)
                result=await rpc(upstream,headers,"workspace_billing",{
                    "p_workspace":workspace,"p_change":body.change.model_dump(mode="json") if body.change else None},dict)
                return present(result,workspace,actor,writes)
        except (TimeoutError,httpx.HTTPError,KeyError,TypeError,ValueError):
            raise HTTPException(503,"Billing unavailable. Read history before submitting a new change.") from None
