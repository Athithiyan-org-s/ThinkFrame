package com.thinkframe.mobile

import android.util.Base64
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.security.MessageDigest

private fun captionRows(rows:JSONArray)= (0 until rows.length()).map{rows.getJSONObject(it)}
private fun captionLanguage(row:JSONObject):String?=if(row.isNull("language"))null else row.getString("language")
private fun captionTextValid(text:String)=text.isNotBlank() && text.toByteArray(Charsets.UTF_8).size<=384 &&
    text.none{it.isISOControl() || it in "<>&"} && "-->" !in text

private fun requireCaptionHistory(value:JSONObject,workspace:String,actor:String,job:String,
                                  generated:String,sourceToken:String,sourceDigest:String){
    require(value.getString("workspace_id")==workspace && value.getString("actor_id")==actor &&
        value.getString("job_id")==job && value.getString("generated_sha256")==generated &&
        value.getString("source_token")==sourceToken && value.getString("source_sha256")==sourceDigest)
    val version=value.getInt("version");val head=value.getInt("head_revision")
    val rows=captionRows(value.getJSONArray("history"))
    require(version in 0..64 && head in 0..version && rows.size in 1..65 &&
        rows.map{it.getInt("revision")}.distinct().size==rows.size &&
        rows.any{it.getInt("revision")==0 && it.getString("origin")=="generated" && it.getString("sha256")==generated} &&
        rows.any{it.getInt("revision")==head && it.getString("sha256")==value.getString("head_sha256")} &&
        rows.all{it.getInt("revision") in 0..version && (it.getInt("revision")==0)==(it.getString("origin")=="generated") &&
            it.getString("origin") in setOf("generated","user_edited") && it.getString("mime") in setOf("application/x-subrip","text/vtt") &&
            it.getString("language_origin") in setOf("model_reported","user_supplied","unspecified") && it.getInt("bytes") in 44..16384})
    val selected=value.optJSONObject("selected")
    if(selected==null){require(value.isNull("export"));return}
    val cues=captionRows(selected.getJSONArray("cues"))
    require(!value.isNull("export") && cues.size in 1..128 && rows.any{
        it.getInt("revision")==selected.getInt("revision") && it.getString("sha256")==selected.getString("sha256") &&
            it.getString("mime")==selected.getString("mime") && it.getString("origin")==selected.getString("origin") &&
            captionLanguage(it)==captionLanguage(selected) && it.getString("language_origin")==selected.getString("language_origin")} && cues.withIndex().all{(index,cue)->
        cue.getInt("ordinal")==index+1 && cue.getLong("start_ms")>=0 && cue.getLong("end_ms")>cue.getLong("start_ms") && cue.getLong("end_ms")<=120000 &&
            (index==0 || cue.getLong("start_ms")>=cues[index-1].getLong("end_ms")) &&
            cue.getString("text").toByteArray(Charsets.UTF_8).size in 1..384})
}

@Composable
internal fun CaptionRevisions(api:NativeApi,workspace:String,actor:String,job:String,
    generatedDigest:String,sourceToken:String,sourceDigest:String,enabled:Boolean,export:(String,ByteArray)->Unit){
    val scope=rememberCoroutineScope()
    val owner=remember(api,workspace,actor,job){Any()}
    val currentOwner by rememberUpdatedState(owner)
    var history by remember(owner){mutableStateOf<JSONObject?>(null)}
    var texts by remember(owner){mutableStateOf<List<String>>(emptyList())}
    var language by remember(owner){mutableStateOf("")}
    var format by remember(owner){mutableStateOf("srt")}
    var saveConsent by remember(owner){mutableStateOf(false)}
    var eraseConsent by remember(owner){mutableStateOf(false)}
    var busy by remember(owner){mutableStateOf(false)}
    var uncertain by remember(owner){mutableStateOf(false)}
    var notice by remember(owner){mutableStateOf("")}
    var prepared by remember(owner){mutableStateOf<Pair<String,ByteArray>?>(null)}
    var activeRequest by remember(owner){mutableStateOf<Job?>(null)}
    DisposableEffect(owner){onDispose{activeRequest?.cancel();prepared=null}}
    val ready=enabled && !busy
    fun send(action:String,revision:Int?=null,exportFormat:String?=null){
        if(!ready)return
        val mutation=action in setOf("append","erase")
        val reviewed=history;val selected=reviewed?.optJSONObject("selected")
        val edits=texts.toList();val userLanguage=language.trim();val selectedFormat=format
        if(action=="append" && (reviewed==null || selected==null || reviewed.getInt("version")>=63 || uncertain || !saveConsent ||
            selected.getInt("revision")!=reviewed.getInt("head_revision") || selected.getString("sha256")!=reviewed.getString("head_sha256") ||
            edits.size!=selected.getJSONArray("cues").length() || edits.any{!captionTextValid(it)}))return
        if(action=="erase" && (reviewed==null || reviewed.getInt("head_revision")==0 || reviewed.getInt("version")>=64 || uncertain || !eraseConsent))return
        busy=true;prepared=null;saveConsent=false;eraseConsent=false;notice="Contacting private caption history…"
        activeRequest=scope.launch{
            try{
                require(api.approvalIdentity()==actor)
                currentCoroutineContext().ensureActive();if(currentOwner!==owner)return@launch
                val body=JSONObject().put("operation","caption_revisions").put("action",action).put("job_id",job).put("consent",mutation)
                if(mutation){
                    body.put("expected_version",checkNotNull(reviewed).getInt("version")).put("expected_sha256",reviewed.getString("head_sha256"))
                }
                if(action=="append"){
                    val ordered=JSONArray();edits.forEachIndexed{index,text->ordered.put(JSONObject().put("ordinal",index+1).put("text",text))}
                    body.put("edits",ordered).put("format",selectedFormat).put("language",userLanguage.takeIf{it.isNotEmpty()}?:JSONObject.NULL)
                }
                if(revision!=null)body.put("revision",revision)
                if(exportFormat!=null)body.put("format",exportFormat)
                val result=JSONObject(api.templateCommand(workspace,actor,"workflow",body))
                currentCoroutineContext().ensureActive();if(currentOwner!==owner)return@launch
                require(api.approvalIdentity()==actor)
                currentCoroutineContext().ensureActive();if(currentOwner!==owner)return@launch
                requireCaptionHistory(result,workspace,actor,job,generatedDigest,sourceToken,sourceDigest)
                val updated=result.optJSONObject("selected")
                if(revision!=null){
                    val expected=captionRows(checkNotNull(reviewed).getJSONArray("history")).first{it.getInt("revision")==revision}
                    require(updated!=null && updated.getInt("revision")==revision && updated.getString("sha256")==expected.getString("sha256"))
                }
                if(action=="append"){
                    val old=captionRows(checkNotNull(selected).getJSONArray("cues"))
                    val cues=captionRows(checkNotNull(updated).getJSONArray("cues"))
                    require(result.getInt("version")==checkNotNull(reviewed).getInt("version")+1 &&
                        result.getInt("head_revision")==result.getInt("version") && updated.getInt("revision")==result.getInt("head_revision") &&
                        updated.getString("origin")=="user_edited" && updated.getString("sha256")==result.getString("head_sha256") &&
                        captionLanguage(updated)==userLanguage.takeIf{it.isNotEmpty()} && cues.size==old.size && cues.withIndex().all{(index,cue)->
                            cue.getInt("ordinal")==old[index].getInt("ordinal") && cue.getLong("start_ms")==old[index].getLong("start_ms") &&
                                cue.getLong("end_ms")==old[index].getLong("end_ms") && cue.getString("text")==edits[index]})
                }else if(action=="erase"){
                    require(result.getInt("version")==checkNotNull(reviewed).getInt("version")+1 && result.getInt("head_revision")==0 &&
                        result.getString("head_sha256")==generatedDigest && result.getJSONArray("history").length()==1 &&
                        (updated==null || updated.getInt("revision")==0))
                }else if(action=="read" && revision==null)require(updated!=null && updated.getInt("revision")==result.getInt("head_revision"))
                if(action=="history")require(updated==null && result.isNull("export"))
                if(exportFormat!=null){
                    val artifact=result.getJSONObject("export")
                    require(artifact.getString("format")==exportFormat && artifact.getString("mime")==
                        if(exportFormat=="srt")"application/x-subrip" else "text/vtt")
                    val bytes=Base64.decode(artifact.getString("data"),Base64.NO_WRAP)
                    val digest=MessageDigest.getInstance("SHA-256").digest(bytes).joinToString(""){"%02x".format(it)}
                    require(bytes.size in 44..16384 && bytes.size==artifact.getInt("bytes") && digest==artifact.getString("sha256") &&
                        Base64.encodeToString(bytes,Base64.NO_WRAP)==artifact.getString("data") &&
                        artifact.getString("filename")=="thinkframe-captions-"+job+"-r"+checkNotNull(updated).getInt("revision")+"."+exportFormat)
                    prepared=artifact.getString("filename") to bytes
                }
                history=result;uncertain=false
                texts=updated?.getJSONArray("cues")?.let{captionRows(it).map{cue->cue.getString("text")}}?:emptyList()
                language=if(updated?.optString("origin")=="user_edited")captionLanguage(updated)?:"" else ""
                format=if(updated?.optString("mime")=="text/vtt")"vtt" else "srt"
                notice=when{action=="append"->"Immutable user-edited revision saved. History refreshed from the server."
                    action=="erase"->"Edited history erased. The generated original retains its source-access and retention controls."
                    exportFormat!=null->"Authenticated export digest verified."
                    action=="history"->"Revision metadata loaded. Reading caption text still requires current source access."
                    else->"Authoritative caption history loaded."}
            }catch(e:CancellationException){throw e}
            catch(_:Exception){if(currentOwner===owner){
                if(mutation)uncertain=true
                notice=if(mutation)"Caption operation unconfirmed or history changed. Reload current metadata before another change. No retry was sent."
                    else "Caption read unavailable. Load revision metadata to review or erase retained edits. No content was changed."
            }}
            finally{if(currentOwner===owner)busy=false}
        }
    }
    Column(verticalArrangement=Arrangement.spacedBy(8.dp)){
        Text("Caption text revisions and private export",style=MaterialTheme.typography.titleMedium)
        Text("Generated timestamps remain unchanged. Edited text is labelled user-edited and does not verify subtitle alignment. Regeneration requires a separately approved media job.")
        TextButton({send("read")},enabled=ready){Text("Load current caption head")}
        TextButton({send("history")},enabled=ready){Text("Load revision metadata only")}
        Text(notice)
        history?.let{view->
            Text("History version "+view.getInt("version")+" · Current revision "+view.getInt("head_revision")+" · Expires "+view.getString("expires_at"))
            SelectionContainer{Text("Source version: "+view.getString("source_token")+"\nSource SHA-256: "+view.getString("source_sha256")+
                "\nGenerated SHA-256: "+view.getString("generated_sha256")+"\nHead SHA-256: "+view.getString("head_sha256"))}
            captionRows(view.getJSONArray("history")).forEach{item->
                Text("Revision "+item.getInt("revision")+" · "+(if(item.getString("origin")=="generated")"Generated original" else "User-edited text")+
                    " · "+item.getString("created_at")+" · "+(captionLanguage(item)?:"Language unspecified")+" · "+item.getString("language_origin").replace('_',' '))
                TextButton({send("read",item.getInt("revision"))},enabled=ready){Text("Read revision "+item.getInt("revision"))}
            }
            view.optJSONObject("selected")?.let{selected->
                val editable=selected.getInt("revision")==view.getInt("head_revision") && selected.getString("sha256")==view.getString("head_sha256") && view.getInt("version")<63 && !uncertain
                Text("Selected revision "+selected.getInt("revision")+" · "+(if(selected.getString("origin")=="generated")"Generated original" else "User-edited text"))
                if(!editable)Text("This revision is read-only. Load the current head to prepare an edit when the retained history permits it.")
                captionRows(selected.getJSONArray("cues")).forEachIndexed{index,cue->
                    Text("Cue "+cue.getInt("ordinal")+" · "+cue.getLong("start_ms")+"–"+cue.getLong("end_ms")+" ms (fixed)")
                    OutlinedTextField(texts.getOrElse(index){cue.getString("text")},{value->texts=texts.mapIndexed{offset,text->if(offset==index)value else text};saveConsent=false},
                        enabled=ready&&editable,singleLine=true,label={Text("Caption text for cue "+cue.getInt("ordinal"))})
                }
                Text("Each cue permits one printable line, up to 384 UTF-8 bytes, without caption markup.")
                OutlinedTextField(language,{language=it;saveConsent=false},enabled=ready&&editable,singleLine=true,label={Text("Language supplied by you (optional, e.g. en or ta-IN)")})
                Row{listOf("srt","vtt").forEach{item->FilterChip(selected=format==item,onClick={format=item;saveConsent=false},enabled=ready&&editable,label={Text(item.uppercase())})}}
                Row{Checkbox(saveConsent,{saveConsent=it},enabled=ready&&editable);Text("Save this exact text and language as a new immutable revision with the displayed timestamps.")}
                Button({send("append")},enabled=ready&&editable&&saveConsent&&texts.all{captionTextValid(it)}&&
                    (language.isBlank()||language.trim().matches(Regex("^[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8}){0,3}$")))){Text("Save user-edited revision")}
                TextButton({send("read",selected.getInt("revision"),"srt")},enabled=ready){Text("Prepare private SRT export")}
                TextButton({send("read",selected.getInt("revision"),"vtt")},enabled=ready){Text("Prepare private WebVTT export")}
            }
            if(view.getInt("head_revision")>0){
                Text("Erasing edited history removes all user-edited revisions. The generated original and parent media job have separate deletion controls.")
                Row{Checkbox(eraseConsent,{eraseConsent=it},enabled=ready&&!uncertain);Text("Permanently erase this edited caption history.")}
                TextButton({send("erase")},enabled=ready&&!uncertain&&eraseConsent){Text("Erase edited revisions")}
            }
            if(view.getInt("version")>=63)Text("The edit limit has been reached. Any remaining edited history can still be erased.")
        }
        prepared?.let{(name,bytes)->Button({export(name,bytes)},enabled=ready){Text("Export verified "+name)}}
    }
}
