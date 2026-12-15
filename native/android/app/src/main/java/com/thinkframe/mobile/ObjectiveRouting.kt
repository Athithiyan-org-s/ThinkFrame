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

data class PendingGraphCancellation(val operation:String,val root:String,val node:String,val digest:String)

@Composable
fun ObjectiveRouting(api:NativeApi, workspace:String, back:()->Unit) {
    val scope=rememberCoroutineScope()
    var objective by remember(workspace){mutableStateOf("")}
    var stopping by remember(workspace){mutableStateOf<String?>(null)}
    var joinReleased by remember(workspace){mutableStateOf(false)}
    var graphOutline by remember(workspace){mutableStateOf(false)}
    var reviewedBody by remember(workspace){mutableStateOf<String?>(null)}
    var reviewedEndpoint by remember(workspace){mutableStateOf("routes")}
    var source by remember(workspace){mutableStateOf("")}
    var preference by remember(workspace){mutableStateOf("local")}
    var delay by remember(workspace){mutableStateOf("0")}
    var seconds by remember(workspace){mutableStateOf("300")}
    var maximum by remember(workspace){mutableStateOf("256")}
    var total by remember(workspace){mutableStateOf("")}
    var report by remember(workspace){mutableStateOf<JSONObject?>(null)}
    var notice by remember(workspace){mutableStateOf("")}
    var busy by remember(workspace){mutableStateOf(false)}
    var selectedMediaRoute by remember(workspace){mutableStateOf("")}
    var selectedMediaSource by remember(workspace){mutableStateOf("")}
    var selectedCaptionSource by remember(workspace){mutableStateOf("")}
    var pendingGraphCancellation by remember(workspace){mutableStateOf<PendingGraphCancellation?>(null)}
    fun send(action:String,digest:String?=null,root:String?=null,graphRoot:String?=null,node:String?=null,planDigest:String?=null,
        requestId:String?=null,mediaRoute:JSONObject?=null,mediaSource:String?=null,mediaCaptionSource:String?=null){
        stopping=null
        if(busy)return
        busy=true
        val previous=report
        report=null
        notice="Contacting workspace…"
        scope.launch {
            try {
                val actor=api.approvalIdentity()
                val id=if(root!=null){require(previous?.getString("actor_id")==actor);root}else if(requestId!=null){requestId}else if(digest==null) UUID.randomUUID().toString() else {
                    val preview=checkNotNull(previous)
                    require(preview.getString("actor_id")==actor)
                    preview.getString("id")
                }
                var body=JSONObject().put("operation",action).put("id",id)
                if(root!=null){body.put("consent",action=="stop"||action=="bind_graph");if(planDigest!=null)body.put("graph_digest",planDigest)}
                else if(graphRoot!=null&&node!=null&&planDigest!=null){
                    body.put("graph_root",graphRoot).put("graph_node",node).put("graph_digest",planDigest)
                    if(action=="cancel_node"||action=="cancel_branch")body.put("consent",true)
                    if(mediaRoute!=null)body.put("media_route",mediaRoute)
                    if(mediaSource!=null)body.put("media_source_token",mediaSource)
                    if(mediaCaptionSource!=null)body.put("media_caption_source_token",mediaCaptionSource)
                }
                else if(action!="history"){
                    body.put("objective",objective).put("seconds",seconds.toInt()).put("delay",delay.toInt()).put("max_output",maximum.toInt())
                        .put("preference",if(preference=="hosted")"gemini" else preference).put("graph_outline",graphOutline)
                    if(source.isNotBlank())body.put("source_id",source.trim()).put("join_released",preference=="local"&&joinReleased)
                    if(total.isNotEmpty())body.put("aggregate_total_limit",total.toInt())
                }
                var endpoint=when {
                    root!=null||graphRoot!=null->"routes"
                    preference=="local" && source.isBlank()->"localRoutes"
                    preference=="hosted" && source.isBlank()->"hostedRoutes"
                    else->"routes"
                }
                if(digest!=null){body=JSONObject(checkNotNull(reviewedBody)).put("operation","submit").put("decision",digest).put("consent",true);endpoint=reviewedEndpoint}
                val result=JSONObject(api.templateCommand(workspace,actor,endpoint,body))
                require(result.getString("id")==id && result.getString("workspace_id")==workspace &&
                    result.getString("actor_id")==actor)
                if(action=="stop")notice="Stop requested. Sent requests still require settlement."
                else if(action=="cancel_node"||action=="cancel_branch"){
                    report=result
                    notice="Graph cancellation · "+result.optString("state")+". Refresh graph for current node states."
                }
                else if(digest==null){
                    if(action=="preview"){reviewedBody=body.toString();reviewedEndpoint=endpoint}
                    report=result
                    notice=result.optString("strategy")+" "+result.optString("reason")
                } else {
                    require(result.optString("decision")==digest || result.optString("strategy")=="tool")
                    notice=id+" · "+result.optString("state")+". Open run history for activity and cancellation."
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
            Row { Checkbox(graphOutline,{graphOutline=it});Text("Draft a private model-generated graph") }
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
            view.optJSONArray("nodes")?.let { nodes->
                Text("Reviewed graph · "+view.getString("state")+" · objective "+view.optString("objective_state","not reported"))
                Text("Binding the plan grants no inference permission. Review each exact node route.")
                repeat(nodes.length()){i->
                    val n=nodes.getJSONObject(i)
                    Text(n.getString("id")+" · "+n.getString("action")+" · "+n.getString("state"))
                    SelectionContainer { Text(n.getString("objective")) }
                    Text("Dependencies: "+n.getJSONArray("after").toString()+" · output cap "+n.getInt("max_output"))
                    if(!n.isNull("when"))Text("Condition · "+n.getJSONObject("when").toString())
                    if(!n.isNull("tool"))Text("Tool · "+n.getString("tool"))
                    if(!n.isNull("input"))SelectionContainer { Text(n.getString("input")) }
                    if(!n.isNull("skipped_dependencies"))Text("Skipped · "+n.getJSONArray("skipped_dependencies").toString())
                    if(!n.isNull("unavailable_dependencies"))Text("Unavailable · "+n.getJSONArray("unavailable_dependencies").toString())
                    if(!n.isNull("pending_dependencies"))Text("Pending · "+n.getJSONArray("pending_dependencies").toString())
                    if(!n.isNull("uncertain_dependencies"))Text("Uncertain · "+n.getJSONArray("uncertain_dependencies").toString())
                    if(!n.isNull("blocked_reason"))Text("Blocked · "+n.getString("blocked_reason"))
                    if(!n.isNull("execution_state"))Text("Execution · "+n.getString("execution_state"))
                    if(!n.isNull("job_id")){
                        Text(n.getString("job_id"))
                        if(n.optString("state")=="queued"||n.optString("state")=="running"){
                            Button({pendingGraphCancellation=PendingGraphCancellation("cancel_node",view.getString("id"),
                                n.getString("id"),view.getString("graph_digest"))}){
                                Text("Cancel node")
                            }
                        }
                        Button({pendingGraphCancellation=PendingGraphCancellation("cancel_branch",view.getString("id"),
                            n.getString("id"),view.getString("graph_digest"))}){
                            Text("Cancel specialist branch")
                        }
                    }
                    if(n.getBoolean("ready"))Button({
                        selectedMediaRoute="";selectedMediaSource="";selectedCaptionSource=""
                        send("preview",graphRoot=view.getString("id"),node=n.getString("id"),planDigest=view.getString("graph_digest"))
                    }){Text("Review exact node route")}
                }
                if(view.getString("state")=="review")Button({send("bind_graph",root=view.getString("id"),planDigest=view.getString("graph_digest"))}){Text("Bind this reviewed plan (no inference)")}
                OutlinedButton({send("graph",root=view.getString("id"))}){Text("Refresh graph")}
            }
            if(view.optString("strategy")=="graph" && view.optString("operation_kind")=="tool" && !view.isNull("node")){
                val node=view.getJSONObject("node")
                Text("Review exact graph tool or knowledge node")
                Text(view.optString("signal"))
                SelectionContainer { Text(node.getString("objective")) }
                Text("Action · "+node.getString("action")+" · "+node.optString("tool"))
                if(!node.isNull("input"))SelectionContainer { Text(node.getString("input")) }
                Text("Dependencies · "+node.getJSONArray("after").toString())
                Button({send("submit",view.getString("decision"))},enabled=!view.isNull("decision")){Text("Approve and run this exact node")}
            }
            if(view.has("cancellations")){
                Text("Cancellation receipts")
                val cancellations=view.optJSONArray("cancellations")?:org.json.JSONArray()
                repeat(cancellations.length()){i->
                    val item=cancellations.getJSONObject(i)
                    Text(item.optString("node")+" · "+item.optString("state")+" · "+item.optString("job_id"))
                }
                OutlinedButton({send("graph",root=view.getString("id"))}){Text("Refresh graph after cancellation")}
            }
            if(view.optString("strategy")=="graph" && view.optString("operation_kind")=="media" && !view.isNull("node")){
                val node=view.getJSONObject("node")
                Text("Review registered media operation")
                Text(view.optString("signal"))
                SelectionContainer { Text(node.optString("objective")) }
                Text("Family · "+node.optString("family")+" · Operation · "+node.optString("prompt")+" · Seed · "+node.optInt("seed"))
                Text("Dependencies · "+node.optJSONArray("after").toString())
                val routes=view.optJSONArray("media_routes")?:org.json.JSONArray()
                val sources=view.optJSONArray("media_sources")?:org.json.JSONArray()
                val captions=view.optJSONArray("caption_sources")?:org.json.JSONArray()
                if(view.optString("state")=="eligible" && !view.isNull("decision")){
                    val selection=view.optJSONObject("selection")
                    val selectedRoute=selection?.optJSONObject("route")
                    Text("Deployment · "+(selectedRoute?.optString("model")?: ""))
                    Text("Source · "+(selection?.optJSONObject("source")?.optString("title")?: "No source (generation)"))
                    Text("Caption sidecar · "+(selection?.optJSONObject("caption")?.optString("title")?: "None"))
                    Button({send("submit",view.getString("decision"))}){Text("Approve and queue this exact media operation")}
                    Button({send("preview",graphRoot=view.getString("graph_root"),node=view.getString("graph_node"),
                        planDigest=view.getString("graph_digest"),requestId=view.getString("id"))}){Text("Change media selection")}
                }else{
                    Text("Registered deployments")
                    repeat(routes.length()){i->
                        val route=routes.getJSONObject(i)
                        Row {
                            RadioButton(selectedMediaRoute==i.toString(),{selectedMediaRoute=i.toString()})
                            Text(route.optString("model")+" · "+route.optString("revision")+" · "+route.optString("device")+
                                " · "+route.optInt("memory_mib")+" MiB")
                        }
                    }
                    if(view.optBoolean("requires_source")){
                        Text("Private source versions")
                        repeat(sources.length()){i->
                            val source=sources.getJSONObject(i)
                            Row {
                                RadioButton(selectedMediaSource==source.optString("token"),{selectedMediaSource=source.optString("token")})
                                Text(source.optString("title")+" · "+source.optString("mime")+" · "+source.optInt("size")+" bytes")
                            }
                        }
                    }
                    if(captions.length()>0){
                        Text("Optional caption sidecar")
                        Row { RadioButton(selectedCaptionSource.isEmpty(),{selectedCaptionSource=""});Text("None") }
                        repeat(captions.length()){i->
                            val source=captions.getJSONObject(i)
                            Row {
                                RadioButton(selectedCaptionSource==source.optString("token"),{selectedCaptionSource=source.optString("token")})
                                Text(source.optString("title")+" · "+source.optString("mime")+" · "+source.optInt("size")+" bytes")
                            }
                        }
                    }
                    Button({
                        val index=selectedMediaRoute.toIntOrNull()
                        if(index!=null && index in 0 until routes.length() &&
                            (!view.optBoolean("requires_source") || selectedMediaSource.isNotEmpty())){
                            send("preview",graphRoot=view.getString("graph_root"),node=view.getString("graph_node"),
                                planDigest=view.getString("graph_digest"),requestId=view.getString("id"),
                                mediaRoute=routes.getJSONObject(index),mediaSource=selectedMediaSource.takeIf{it.isNotEmpty()},
                                mediaCaptionSource=selectedCaptionSource.takeIf{it.isNotEmpty()})
                        }
                    },enabled=selectedMediaRoute.isNotEmpty() && (!view.optBoolean("requires_source") || selectedMediaSource.isNotEmpty())){
                        Text("Preview exact media selection")
                    }
                }
            }
            view.optJSONArray("routes")?.let { routes->
                repeat(routes.length()){ i->
                    val r=routes.getJSONObject(i)
                    if(r.optString("provider")!="local_tool"){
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
                    if(!h.isNull("root_id")&&h.optJSONObject("budget")?.optBoolean("graph_requested")==true){
                        OutlinedButton({send("graph",root=h.getString("root_id"))}){Text("Review graph")}
                    }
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
    pendingGraphCancellation?.let { pending ->
        AlertDialog(
            onDismissRequest={pendingGraphCancellation=null},
            title={Text(if(pending.operation=="cancel_branch")"Cancel specialist branch?" else "Cancel graph node?")},
            text={Text("In-flight work may still settle or require reconciliation. Cancelling a specialist branch preserves final synthesis where released partial evidence remains eligible.")},
            confirmButton={
                TextButton(onClick={
                    pendingGraphCancellation=null
                    send(pending.operation,graphRoot=pending.root,node=pending.node,
                        planDigest=pending.digest,requestId=pending.root)
                }){Text("Confirm cancellation")}
            },
            dismissButton={TextButton(onClick={pendingGraphCancellation=null}){Text("Keep running")}}
        )
    }
}}
