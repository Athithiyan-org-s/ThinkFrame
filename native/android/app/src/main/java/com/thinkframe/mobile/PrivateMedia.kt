package com.thinkframe.mobile

import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import org.json.JSONArray
import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.util.UUID

private val formats=mapOf("png" to "image/png","jpg" to "image/jpeg","webp" to "image/webp","wav" to "audio/wav",
    "mp3" to "audio/mpeg","mp4" to "video/mp4","webm" to "video/webm",
    "aiff" to "audio/aiff","bmp" to "image/bmp","mov" to "video/quicktime")
private val pathRegex=Regex("[a-f0-9-]{36}[.](png|jpg|webp|bmp|wav|mp3|aiff|mp4|webm|mov)")
internal fun mediaType(workspace:String,user:String,path:String):String{
    val prefix=workspace+"/"+user+"/"
    require(path.startsWith(prefix)&&pathRegex.matches(path.removePrefix(prefix)))
    return formats.getValue(path.substringAfterLast('.'))
}
internal fun readMedia(input:InputStream,limit:Int=33554432):ByteArray{
    val out=ByteArrayOutputStream()
    val chunk=ByteArray(65536)
    while(true){
        val size=input.read(chunk)
        if(size<0)break
        require(size>0&&out.size()+size<=limit)
        out.write(chunk,0,size)
    }
    require(out.size()>0)
    return out.toByteArray()
}
private data class ConfirmMedia(val text:String,val apply:()->Unit)

@Composable
fun PrivateMedia(api:NativeApi,workspace:String,back:()->Unit){
    val scope=rememberCoroutineScope()
    val resolver=LocalContext.current.contentResolver
    var actor by remember(workspace){mutableStateOf<String?>(null)}
    var files by remember(workspace){mutableStateOf(emptyList<JSONObject>())}
    var jobs by remember(workspace){mutableStateOf(emptyList<JSONObject>())}
    var title by remember{mutableStateOf("")}
    var notice by remember{mutableStateOf("")}
    var busy by remember{mutableStateOf(false)}
    var pending by remember{mutableStateOf<ConfirmMedia?>(null)}
    var editing by remember(workspace){mutableStateOf<String?>(null)}
    var selected by remember{mutableStateOf<String?>(null)}

    fun load(action:String="files",path:String?=null,id:String?=null,uri:Uri?=null,copy:Pair<String,ByteArray>?=null){
        if(busy)return
        busy=true;notice=""
        scope.launch{
            try{
                val user=api.approvalIdentity()
                require(actor==null||actor==user)
                actor=user
                suspend fun records(body:JSONObject):List<JSONObject>{
                    val data=JSONArray(api.templateCommand(workspace,user,"workflow",body))
                    require(data.length()<=20)
                    return List(data.length()){i->
                        val row=data.getJSONObject(i)
                        require(row.getString("actor_id")==user&&row.getString("workspace_id")==workspace)
                        mediaType(workspace,user,row.getString("path"))
                        row
                    }
                }
                if(action in listOf("submit","list","cancel","erase")){
                    val cmd=JSONObject().put("operation","speech").put("action",action)
                        .put("consent",action=="submit"||action=="erase")
                    if(path!=null)cmd.put("path",path)
                    if(action!="list")cmd.put("id",id?:UUID.randomUUID().toString())
                    jobs=records(cmd).onEach{job->
                        UUID.fromString(job.getString("id"))
                        require((job.getString("path").endsWith(".wav")||job.getString("path").endsWith(".aiff"))&&(job.isNull("text")||job.getString("state")=="succeeded"))
                        job.getString("expires_at");job.getString("state")
                    }
                    notice=jobs.size.toString()+" speech jobs."
                    return@launch
                }
                suspend fun saveCopy(name:String,mime:String,bytes:ByteArray){
                    val slot=records(JSONObject().put("operation","media_reserve").put("title",name).put("mime",mime)).single()
                    val destination=slot.getString("path")
                    require(mediaType(workspace,user,destination)==mime)
                    api.mediaObject(workspace,user,destination,"upload",bytes)
                }
                if(action=="copy"&&copy!=null){
                    saveCopy(copy.first,if(copy.first.endsWith(".wav"))"audio/wav" else "image/png",copy.second)
                    editing=null
                }else if(action=="upload"){
                    require(uri!=null&&uri.scheme=="content")
                    val mime=when(val value=resolver.getType(uri)){
                        "audio/x-wav","audio/wave"->"audio/wav"
                         "audio/x-aiff"->"audio/aiff"
                         "image/x-ms-bmp"->"image/bmp"
                        else->checkNotNull(value)
                    }
                    require(mime in formats.values)
                    val bytes=withContext(Dispatchers.IO){checkNotNull(resolver.openInputStream(uri)).use{readMedia(it)}}
                    saveCopy(title,mime,bytes)
                    title=""
                }else if(action=="delete"){
                    api.mediaObject(workspace,user,checkNotNull(path),"delete")
                    jobs=emptyList()
                }else if(action=="download"){
                    require(uri!=null&&uri.scheme=="content")
                    val data=api.mediaObject(workspace,user,checkNotNull(path),"download")
                    withContext(Dispatchers.IO){checkNotNull(resolver.openOutputStream(uri,"wt")).use{it.write(data)}}
                    notice="Saved to device."
                    return@launch
                }
                files=records(JSONObject().put("operation","media_list")).onEach{it.getString("title")}
                notice=files.size.toString()+" private files."
            }catch(e:CancellationException){throw e}
            catch(_:Exception){jobs=emptyList();files=emptyList();notice="Action unconfirmed. Refresh files and jobs before retrying."}
            finally{busy=false}
        }
    }

    val picker=rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()){uri->
        if(uri!=null)pending=ConfirmMedia("Upload the selected file as "+title+" to private workspace storage?"){load("upload",uri=uri)}
    }
    val save=rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/octet-stream")){uri->
        val path=selected
        if(uri!=null&&path!=null)load("download",path,uri=uri)
        selected=null
    }
    pending?.let{request->
        AlertDialog(onDismissRequest={pending=null},title={Text("Confirm media action")},text={Text(request.text)},
            confirmButton={TextButton({pending=null;request.apply()},enabled=!busy){Text("Confirm")}},
            dismissButton={TextButton({pending=null}){Text("Cancel")}})
    }
    LaunchedEffect(workspace){load()}
    LazyColumn(verticalArrangement=Arrangement.spacedBy(8.dp)){
        item{
            TextButton(back,enabled=!busy){Text("Back")}
            Text("Private media",style=MaterialTheme.typography.titleLarge)
            Text("Up to 32 MiB. Exported files remain outside ThinkFrame.")
            OutlinedTextField(title,{if(it.length<=120)title=it},enabled=!busy,label={Text("Upload title")})
            OutlinedButton({picker.launch((formats.values+listOf("audio/x-wav","audio/x-aiff","image/x-ms-bmp")).toTypedArray())},enabled=!busy&&title.isNotBlank()){Text("Choose file")}
            Button({load()},enabled=!busy){Text("Refresh files")}
            if(busy)LinearProgressIndicator()
            if(notice.isNotEmpty())Text(notice)
        }
        items(files,key={it.getString("path")}){ row->
            val path=row.getString("path")
            Text(row.getString("title")+" · "+path.substringAfterLast('.'))
            TextButton({selected=path;save.launch("thinkframe."+path.substringAfterLast('.'))},enabled=!busy){Text("Save to device")}
            if(path.substringAfterLast('.') in listOf("png","jpg","webp","bmp","wav","mp4","webm","mov")){
                TextButton({editing=if(editing==path)null else path},enabled=!busy){
                    Text(if(editing==path)"Close editor" else "Edit on device")
                }
                if(editing==path)actor?.let{user->
                    MediaDraft(api,workspace,user,path,!busy){name,bytes->
                        pending=ConfirmMedia("Upload "+name+" as a separate private file?"){load("copy",copy=name to bytes)}
                    }
                }
            }
            if(path.endsWith(".wav")||path.endsWith(".aiff"))TextButton({pending=ConfirmMedia("Process this private PCM audio locally and retain the transcript for up to 24 hours?"){
                load("submit",path)
            }},enabled=!busy){Text("Transcribe locally")}
            TextButton({pending=ConfirmMedia("Delete "+row.getString("title")+" from storage?"){load("delete",path)}},enabled=!busy){Text("Delete file")}
        }
        item{
            Text("Uncompressed 8/16/24/32-bit PCM WAV or AIFF, mono or stereo, 8–48 kHz, 0.25–20 seconds, up to 4 MiB.")
            Button({load("list")},enabled=!busy){Text("Refresh speech jobs")}
        }
        items(jobs){ row->
            val state=row.getString("state")
            val id=row.getString("id")
            val path=row.getString("path")
            Text(state+" · "+(files.firstOrNull{it.getString("path")==path}?.getString("title")?:path))
            Text("Expires "+row.getString("expires_at"))
            if(!row.isNull("text"))SelectionContainer{Text(row.getString("text"))}
            else if(state=="succeeded")Text("Source unavailable. Transcript hidden.")
            if(state in listOf("queued","running"))TextButton({load("cancel",id=id)},enabled=!busy){Text("Request cancellation")}
            else TextButton({pending=ConfirmMedia("Erase the transcript? The source remains."){load("erase",id=id)}},enabled=!busy){Text("Erase transcript")}
        }
    }
}
