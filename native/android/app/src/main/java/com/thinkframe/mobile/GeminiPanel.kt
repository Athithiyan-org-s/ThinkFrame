package com.thinkframe.mobile

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import kotlinx.coroutines.delay
import java.util.UUID

@Composable
fun GeminiPanel(api: NativeApi, workspace: Workspace, foreground:Boolean,onBack: () -> Unit) {
    val scope=rememberCoroutineScope()
    var connection by remember(workspace.id) { mutableStateOf<GeminiConnection?>(null) }
    var source by remember(workspace.id){mutableStateOf<String?>(null)}
    var thread by remember(workspace.id){mutableStateOf<String?>(null)}
    var offset by remember(workspace.id){mutableStateOf(0)}
    var action by remember(workspace.id){mutableStateOf("continue")}
    var history by remember(workspace.id) { mutableStateOf(emptyList<GeminiRun>()) }
    var key by remember(workspace.id) { mutableStateOf("") }
    var objective by remember(workspace.id) { mutableStateOf<GeminiObjective?>(null) }
    var prompt by remember(workspace.id) { mutableStateOf("") }
    var consent by remember(workspace.id) { mutableStateOf(false) }
    var pending by remember(workspace.id) { mutableStateOf<String?>(null) }
    var notice by remember(workspace.id) { mutableStateOf("") }
    var available by remember(workspace.id) { mutableStateOf(false) }
    var busy by remember(workspace.id) { mutableStateOf(false) }
    var disconnect by remember(workspace.id) { mutableStateOf(false) }
    var remove by remember(workspace.id) { mutableStateOf<GeminiRun?>(null) }
    var streamNotice by remember(workspace.id){mutableStateOf("")}
    var runAlerts by remember(workspace.id){mutableStateOf(false)}
    val notificationContext=LocalContext.current

    fun prepare(run:GeminiRun,mode:String) {
        action=mode
        source=run.id
        consent=false
        prompt=if(mode=="continue") "" else run.prompt
    }
    suspend fun reload() {
        busy=true; connection=null; history=emptyList(); available=false;streamNotice=""
        try {
            try { connection=api.geminiConnection(workspace.id) }
            catch(e:CancellationException){throw e}
            catch(_:Exception){notice="Connection unavailable."}
            history=api.geminiRuns(workspace.id,thread,offset); available=true
            if(pending!=null && history.any { it.id==pending }) {pending=null;source=null;thread=null;offset=0;prompt="";consent=false}
            notice=if(connection==null)"Connection unavailable." else ""
        } catch(e:CancellationException){throw e}
        catch(_:Exception){notice="Gemini history unavailable. No automatic retry."}
        finally{busy=false}
    }
    fun openObjective(root:String,digest:String?=null,stop:Boolean=false) {
        scope.launch {
            if(busy)return@launch
            busy=true
            try{
                objective=api.objective(workspace.id,root,digest,stop)
                if(digest!=null)reload()
            }catch(e:CancellationException){throw e}
            catch(_:Exception){objective=null;notice="Objective unavailable. Refresh history before another request."}
            finally{busy=false}
        }
    }
    LaunchedEffect(workspace.id){reload()}
    val watched=if(foreground&&!busy)history.firstOrNull{it.active||it.answerState=="accounting_pending"}else null
    LaunchedEffect(workspace.id,watched?.id){
        val initial=watched?:return@LaunchedEffect
        streamNotice="Following verified run snapshots."
        try{
            repeat(6){
                if(!foreground||busy||history.none{it.id==initial.id&&(it.active||it.answerState=="accounting_pending")})return@LaunchedEffect
                api.watchGeminiRun(workspace.id,initial){row->
                    if(foreground&&!busy){
                        val wasPending=history.any{it.id==row.id&&(it.active||it.answerState=="accounting_pending")}
                        history=history.map{if(it.id==row.id)row else it}
                        if(!row.active&&row.answerState!="accounting_pending"){
                            streamNotice="Run state updated: "+row.state
                            if(wasPending&&runAlerts)RunNotifications.post(notificationContext)
                        }
                    }
                }
                delay(500)
            }
            streamNotice="Live update window ended. Refresh to follow again."
        }catch(e:CancellationException){throw e}
        catch(_:SecurityException){history=emptyList();available=false;streamNotice="Run access unavailable. Refresh."}
        catch(_:Exception){streamNotice="Live updates unavailable. Refresh history."}
    }
    LazyColumn(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(8.dp)) {
        item {
            OutlinedButton(onBack,enabled=!busy){Text("Back")}
            if(thread!=null){
                OutlinedButton({thread=null;offset=0;scope.launch{reload()}},enabled=!busy){Text("Recent history")}
                OutlinedButton({offset-=10;scope.launch{reload()}},enabled=!busy&&offset>0){Text("Newer turns")}
                OutlinedButton({offset+=10;scope.launch{reload()}},enabled=!busy&&offset<90&&history.size==10){Text("Older turns")}
            }
            Text("Gemini",style=MaterialTheme.typography.titleLarge)
            Text("Your key is sent only to the configured secure server and is not stored on this device. Verification alone does not authorize inference.")
            OutlinedButton({scope.launch{reload()}},enabled=!busy){Text("Refresh connection and history")}
            if(busy) LinearProgressIndicator(Modifier.fillMaxWidth())
            if(notice.isNotEmpty()) Text(notice)
            if(streamNotice.isNotEmpty())Text(streamNotice)
            RunNotificationControl(runAlerts){runAlerts=it}
            connection?.let { c->
                Text(c.state.replace('_',' ')+" · "+(c.model?:"No model"))
                if(workspace.role=="owner"){
                    OutlinedTextField(key,{key=it},label={Text("Gemini API key")},visualTransformation=PasswordVisualTransformation(),
                        modifier=Modifier.fillMaxWidth(),singleLine=true,enabled=!busy)
                    Button({
                        val value=key;key=""
                        scope.launch {
                            busy=true
                            try { connection=api.saveGeminiConnection(workspace.id,c.revision,value);notice="Key saved; verification pending." }
                            catch(e:CancellationException){throw e}
                            catch(_:Exception){connection=null;notice="Save outcome unavailable. Refresh before retrying."}
                            finally{busy=false}
                        }
                    },enabled=!busy&&key.length in 16..4096){Text("Save or replace key")}
                    if(c.state!="disconnected") OutlinedButton({disconnect=true},enabled=!busy){Text("Disconnect key")}
                }
            }
            Text("One authorized Gemini model. Replies are released only after independent zero-cost verification. No paid fallback.")
            if(available&&workspace.role!="viewer"){
                pending?.let { id->
                    Text("Pending request: "+id)
                    OutlinedButton({
                        scope.launch{
                            busy=true
                            try{api.readGeminiRun(workspace.id,id);pending=null;source=null;thread=null;offset=0;prompt="";consent=false;reload()}
                            catch(e:CancellationException){throw e}
                            catch(_:Exception){notice="Request could not be confirmed. It may still exist."}
                            finally{busy=false}
                        }
                    },enabled=!busy){Text("Read pending request")}
                }
                Text("Objectives up to 1,200 bytes may start with planning. Each follow-up needs separate consent.")
                if(source!=null){
                    Text(if(action=="continue") "Include prior prompt and answer excerpts." else "New turn · "+action)
                    OutlinedButton({source=null;consent=false;prompt=""},enabled=!busy&&pending==null){Text("Start new chat")}
                }
                OutlinedTextField(prompt,{prompt=it;consent=false},label={Text("Prompt")},modifier=Modifier.fillMaxWidth(),enabled=!busy&&pending==null&&(source==null||action!="regenerate"))
                Row {
                    Checkbox(consent,{consent=it},enabled=!busy&&pending==null)
                    Text("Send this prompt to Google Gemini")
                }
                Button({
                    scope.launch{
                        busy=true
                        val id=pending?:UUID.randomUUID().toString();pending=id
                        try{api.submitGeminiRun(workspace.id,id,prompt,consent,source,action);pending=null;source=null;thread=null;offset=0;prompt="";consent=false;reload()}
                        catch(e:CancellationException){throw e}
                        catch(_:Exception){notice="Outcome unavailable. Read or retry the same request ID; do not create another."}
                        finally{busy=false}
                    }
                },enabled=!busy&&consent&&prompt.isNotBlank()&&prompt.encodeToByteArray().size in 1..(if(source!=null&&action=="continue") 2000 else 4000)){
                    Text(if(pending==null)"Submit Gemini prompt" else "Retry same request ID")
                }
            }
        }
        item {
            if(available) objective?.let { view ->
                if(view.state in setOf("ready","waiting")) OutlinedButton({
                    openObjective(view.root,stop=true)
                },enabled=!busy){Text("Stop objective permanently")}
                Column {
                    Text("Objective · "+view.state)
                    Text(view.task)
                    view.steps.forEach { (node,run) ->
                        Text(node+" · "+run.answerState)
                        if(node=="answer")run.answer?.let{ Text(it) }
                    }
                    view.next?.let { proposal ->
                        Text(proposal.model+" · "+proposal.role+" · up to "+proposal.maximum+" tokens")
                        SelectionContainer { Text(proposal.prompt) }
                        Button({openObjective(view.root,proposal.digest)},enabled=!busy && workspace.role!="viewer"){
                            Text("Authorize this Gemini request")
                        }
                    }
                    OutlinedButton({openObjective(view.root)},enabled=!busy){Text("Refresh objective")}
                    OutlinedButton({objective=null},enabled=!busy){Text("Close activity")}
                }
            }
        }
        items(history,key={it.id}){run->
            Card(Modifier.fillMaxWidth()){
                Column(Modifier.padding(12.dp),verticalArrangement=Arrangement.spacedBy(6.dp)){
                    Text(run.state.replace('_',' '),style=MaterialTheme.typography.titleMedium)
                    Text(run.model)
                    Text(run.prompt)
                    if(thread==null) OutlinedButton({thread=run.id;offset=0;scope.launch{reload()}},enabled=!busy){Text("Show conversation")}
                    if(!busy&&pending==null&&workspace.role!="viewer"&&run.state in setOf("succeeded","failed","cancelled")&&run.answerState!="accounting_pending"){
                        if(run.answerState=="available") OutlinedButton({prepare(run,"continue")}){Text("Continue from this answer")}
                        OutlinedButton({prepare(run,"edit")}){Text("Edit as new turn")}
                        OutlinedButton({prepare(run,"regenerate")}){Text("Prepare regeneration")}
                    }
                    if(run.prompt.contains("\"schema\":\"thinkframe.objective.v1\"") &&
                       run.prompt.contains("\"root\":\""+run.id+"\"")){
                        OutlinedButton({openObjective(run.id)},enabled=!busy){Text("Open objective")}
                    }
                    if(run.answerState=="accounting_pending")Text("Awaiting independent cost verification.")
                    run.answer?.let{SelectionContainer{Text(it)};Text("${run.outputTokens} output tokens · independently verified zero cost")}
                    run.error?.let{Text(it)}
                    if(run.active){
                        OutlinedButton({
                            scope.launch{
                                busy=true
                                try{api.cancelGeminiRun(workspace.id,run.id);reload()}
                                catch(e:CancellationException){throw e}
                                catch(_:Exception){notice="Cancel outcome unavailable. Refresh history."}
                                finally{busy=false}
                            }
                        },enabled=!busy){Text("Cancel")}
                    } else OutlinedButton({remove=run},enabled=!busy){Text("Forget run")}
                }
            }
        }
    }
    if(disconnect)AlertDialog(onDismissRequest={disconnect=false},title={Text("Disconnect Gemini key?")},
        text={Text("The connection is revoked on the server. Accounting evidence remains.")},
        dismissButton={TextButton({disconnect=false}){Text("Cancel")}},
        confirmButton={TextButton({
            disconnect=false
            connection?.let{c->
                scope.launch{
                    busy=true
                    try{connection=api.disconnectGeminiConnection(workspace.id,c.revision);notice="Disconnected."}
                    catch(e:CancellationException){throw e}
                    catch(_:Exception){connection=null;notice="Disconnect outcome unavailable. Refresh."}
                    finally{busy=false}
                }
            }
        }){Text("Disconnect")}})
    remove?.let{run->
        AlertDialog(onDismissRequest={remove=null},title={Text("Forget this run?")},text={Text("Delete the saved prompt and answer; accounting evidence is retained.")},
            dismissButton={TextButton({remove=null}){Text("Cancel")}},confirmButton={TextButton({
                remove=null
                scope.launch{
                    busy=true
                    try{objective=null;thread=null;offset=0;api.forgetGeminiRun(workspace.id,run.id);reload()}
                    catch(e:CancellationException){throw e}
                    catch(_:Exception){notice="Forget outcome unavailable. Refresh history."}
                    finally{busy=false}
                }
            }){Text("Forget")}})
    }
}
