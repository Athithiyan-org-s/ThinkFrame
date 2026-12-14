package com.thinkframe.mobile

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import org.json.JSONObject
import java.util.UUID

@Composable
fun ObjectiveRouting(api:NativeApi, workspace:String, back:()->Unit) {
    val scope=rememberCoroutineScope()
    var objective by remember(workspace){mutableStateOf("")}
    var stopping by remember(workspace){mutableStateOf<String?>(null)}
    var joinReleased by remember(workspace){mutableStateOf(false)}
    var source by remember(workspace){mutableStateOf("")}
    var preference by remember(workspace){mutableStateOf("local")}
    var delay by remember(workspace){mutableStateOf("0")}
    var seconds by remember(workspace){mutableStateOf("300")}
    var maximum by remember(workspace){mutableStateOf("256")}
    var total by remember(workspace){mutableStateOf("")}
    var report by remember(workspace){mutableStateOf<JSONObject?>(null)}
    var notice by remember(workspace){mutableStateOf("")}
    var busy by remember(workspace){mutableStateOf(false)}
    fun send(action:String,digest:String?=null,root:String?=null){
        stopping=null
        if(busy)return
        busy=true
        val previous=report
        report=null
        notice="Contacting workspace…"
        scope.launch {
            try {
                val actor=api.approvalIdentity()
                val id=if(root!=null){require(previous?.getString("actor_id")==actor);root}else if(digest==null) UUID.randomUUID().toString() else {
                    val preview=checkNotNull(previous)
                    require(preview.getString("actor_id")==actor)
                    preview.getString("id")
                }
                val body=JSONObject().put("operation",action).put("id",id)
                if(root!=null)body.put("consent",true)
                else if(action!="history"){
                    body.put("objective",objective).put("seconds",seconds.toInt()).put("delay",delay.toInt()).put("max_output",maximum.toInt())
                        .put("preference",if(preference=="hosted")"gemini" else preference)
                    if(source.isNotBlank())body.put("source_id",source.trim()).put("join_released",preference=="local"&&joinReleased)
                    if(total.isNotEmpty())body.put("aggregate_total_limit",total.toInt())
                }
                if(digest!=null)body.put("decision",digest).put("consent",true)
                val endpoint=when {
                    preference=="local" && source.isBlank()->"localRoutes"
                    preference=="hosted" && source.isBlank()->"hostedRoutes"
                    else->"routes"
                }
                val result=JSONObject(api.templateCommand(workspace,actor,endpoint,body))
                require(result.getString("id")==id && result.getString("workspace_id")==workspace &&
                    result.getString("actor_id")==actor)
                if(root!=null)notice="Stop requested. Sent requests still require settlement."
                else if(digest==null){
                    report=result
                    notice=result.optString("strategy")+" "+result.optString("reason")
                } else {
                    require(result.getString("decision")==digest)
                    notice=id+" · "+result.getString("state")+". Open run history for activity and cancellation."
                }
            }catch(e:CancellationException){throw e}
            catch(_:Exception){notice="Route unavailable or changed. Read history before resubmitting."}
            finally{busy=false}
        }
    }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
        OutlinedButton(back,enabled=!busy){Text("Back to workspace")}
        Text("Objective routing",style=MaterialTheme.typography.titleLarge)
        SelectionContainer { Text(notice) }
        val view=report
        if(view==null && !busy){
            OutlinedTextField(objective,{objective=it},label={Text("Objective")})
            OutlinedTextField(source,{source=it;if(it.isNotBlank() && preference=="hosted")preference="gemini"},label={Text("Routed run or workflow occurrence ID")})
            if(source.isNotBlank() && preference=="local"){
                Row {
                    androidx.compose.material3.Checkbox(joinReleased,{joinReleased=it})
                    Text("Synthesize with up to three released sibling branches")
                }
            }
            listOf("local" to "Local only","auto" to "Both, prefer local","gemini" to "Both, prefer Gemini","hosted" to "Gemini only").filter { it.first!="hosted" || source.isBlank() }.forEach{(key,label)->
                Row { RadioButton(preference==key,{preference=key}); Text(label) }
            }
            OutlinedTextField(delay,{delay=it},label={Text("Delay after approval in seconds (0 to 180)")})
            OutlinedTextField(seconds,{seconds=it},label={Text("Deadline including delay (30 to 300 seconds)")})
            OutlinedTextField(maximum,{maximum=it},label={Text("Output tokens (1 to 512)")})
            OutlinedTextField(total,{total=it},label={Text("Hosted ceiling for root or next allocation")})
            Button({send("preview")},enabled=objective.isNotBlank()){Text("Preview exact request")}
        }
        OutlinedButton({send("history")},enabled=!busy){Text("Refresh history and capabilities")}
        if(view!=null){
            OutlinedButton({report=null;notice=""}){Text("Change objective or route")}
            view.optJSONArray("routes")?.let { routes->
                repeat(routes.length()){ i->
                    val r=routes.getJSONObject(i)
                    Text(r.getString("model")+" · "+r.getString("state"))
                    Text(r.getString("reason"))
                    if(r.getString("provider")=="local"){
                        Text("Context: "+r.optString("context_state","unavailable"))
                        r.optJSONObject("context_profile")?.let{p->
                            Text("Advertised "+p.getInt("advertised")+" · configured "+p.getInt("configured")+
                                " · loaded "+p.getInt("loaded")+" · usable "+p.getInt("effective")+" tokens")
                            Text("Input bound "+r.getInt("context_input_bound")+" · reserved output "+r.getInt("context_output_reserved")+
                                " · remaining "+r.getInt("context_remaining")+" · registered output ceiling "+r.getInt("registered_output_ceiling"))
                        }
                    }
                    listOf("allocation","destination","health","deployment","context","max_output","slots","remaining","input_bound").forEach { key->
                        if(!r.isNull(key))Text(key+" · "+r.get(key).toString())
                    }
                    if(!r.isNull("decision")){
                        SelectionContainer { Text(r.getString("prompt")) }
                        Button({send("submit",r.getString("decision"))},enabled=!busy){
                            Text(if(r.getString("provider")=="gemini")"Authorize this transfer to Gemini" else "Confirm local execution")
                        }
                    }
                }
            }
            view.optJSONArray("capabilities")?.let{ rows->
                repeat(rows.length()){i->val c=rows.getJSONObject(i);Text(c.getString("name")+" · "+c.getString("state")+" · "+c.getString("reason"))}
            }
            Text("Recent decisions")
            view.optJSONArray("history")?.let{ rows->
                repeat(rows.length()){i->
                    val h=rows.getJSONObject(i)
                    SelectionContainer { Text(h.getString("id")+" · "+h.getString("model")+" · "+h.getString("created_at")+" · "+h.getString("state")) }
                    if(!h.isNull("root_id"))Text("Root "+h.getString("root_id")+" · revision "+h.getInt("revision"))
                    Text("Eligible from "+h.getString("available_at"))
                    val stopped=h.optJSONObject("budget")?.isNull("stopped_at")==false
                    if(!h.isNull("root_id")&&!stopped){
                        val root=h.getString("root_id")
                        if(stopping==root){
                            Button({send("stop",root=root)}){Text("Confirm stopping all local and hosted branches")}
                            TextButton({stopping=null}){Text("Keep running")}
                        }else OutlinedButton({stopping=root}){Text("Stop objective")}
                    }
                    if(h.getString("state")=="succeeded"&&!stopped){
                        OutlinedButton({source=h.getString("id");if(preference=="hosted")preference="gemini";objective="";report=null}){Text("Use source in next preview")}
                    }
                }
            }
        }
    }
}
