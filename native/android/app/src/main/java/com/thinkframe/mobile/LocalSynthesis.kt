package com.thinkframe.mobile

import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch

data class EvidencePreview(val id:String,val prompt:String,val digest:String)

@Composable
fun LocalSynthesis(api:NativeApi,workspace:String,rows:List<GeminiRun>,enabled:Boolean) {
    val scope=rememberCoroutineScope()
    var goal by remember{mutableStateOf("Compare these answers and explain differences. Cite the source IDs.")}
    var preview by remember{mutableStateOf<EvidencePreview?>(null)}
    var busy by remember{mutableStateOf(false)}
    var saved by remember{mutableStateOf(false)}
    var notice by remember{mutableStateOf("")}
    Text("Synthesize on the workspace server’s local model. Approved excerpts remain in local history if the original is removed.")
    OutlinedTextField(goal,{goal=it;preview=null;notice="";saved=false},label={Text("Local objective")},enabled=enabled&&!busy)
    preview?.let {SelectionContainer{Text(it.prompt)}}
    Button({
        val current=preview
        val id=current?.id?:UUID.randomUUID().toString()
        busy=true;notice=""
        scope.launch{
            try{
                val value=api.transferEvidence(workspace,rows,goal,id,current)
                if(current==null)preview=value
                else {saved=true;notice="Saved in local team runs · "+id}
            }catch(e:CancellationException){throw e}
            catch(_:Exception){notice="Unavailable or unconfirmed. Check local history before retrying the same request."}
            finally{busy=false}
        }
    },enabled=enabled&&!busy&&!saved&&goal.isNotBlank()&&goal.toByteArray().size<=400){
        Text(if(preview==null)"Preview exact excerpts" else "Authorize this copy and queue local analysis")
    }
    if(notice.isNotEmpty())Text(notice)
}
