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
import kotlinx.coroutines.Job
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.util.UUID

data class PendingGraphCancellation(val operation:String,val root:String,val node:String,val digest:String)

private data class PendingGraphAuthorization(
    val operation:String,val workspace:String,val actor:String,val root:String,val node:String,val digest:String,
    val action:String,val objective:String,val tool:String,val input:String,val after:String
)

private fun graphStateLabel(state:String):String=when(state){
    "none","not_authorized"->"Not authorized"
    "authorized"->"Authorized"
    "revoked"->"Revoked"
    "waiting_for_dependencies"->"Waiting for dependencies"
    "waiting_for_resources"->"Waiting for resources"
    "awaiting_additional_approval","awaiting_authorization","awaiting_approval"->"Awaiting additional approval"
    "queued"->"Queued"
    "running"->"Running"
    "released"->"Released"
    "failed"->"Failed"
    "cancelled"->"Cancelled"
    "reconciliation_required","awaiting_reconciliation"->"Reconciliation required"
    else->state.replace('_',' ').replaceFirstChar{it.uppercase()}
}

@Composable
fun ObjectiveRouting(api:NativeApi, workspace:String, back:()->Unit) {
    val scope=rememberCoroutineScope()
    var objective by remember(workspace,api){mutableStateOf("")}
    var stopping by remember(workspace,api){mutableStateOf<String?>(null)}
    var joinReleased by remember(workspace,api){mutableStateOf(false)}
    var graphOutline by remember(workspace,api){mutableStateOf(false)}
    var reviewedBody by remember(workspace,api){mutableStateOf<String?>(null)}
    var reviewedEndpoint by remember(workspace,api){mutableStateOf("routes")}
    var source by remember(workspace,api){mutableStateOf("")}
    var preference by remember(workspace,api){mutableStateOf("local")}
    var delay by remember(workspace,api){mutableStateOf("0")}
    var seconds by remember(workspace,api){mutableStateOf("300")}
    var maximum by remember(workspace,api){mutableStateOf("256")}
    var total by remember(workspace,api){mutableStateOf("")}
    var report by remember(workspace,api){mutableStateOf<JSONObject?>(null)}
    var notice by remember(workspace,api){mutableStateOf("")}
    var busy by remember(workspace,api){mutableStateOf(false)}
    var selectedMediaRoute by remember(workspace,api){mutableStateOf("")}
    var selectedMediaSource by remember(workspace,api){mutableStateOf("")}
    var selectedCaptionSource by remember(workspace,api){mutableStateOf("")}
    var pendingGraphCancellation by remember(workspace,api){mutableStateOf<PendingGraphCancellation?>(null)}
    var pendingGraphAuthorization by remember(workspace,api){mutableStateOf<PendingGraphAuthorization?>(null)}
    val requestOwner=remember(workspace,api){Any()}
    val currentRequestOwner by rememberUpdatedState(requestOwner)
    var activeRequest by remember(workspace,api){mutableStateOf<Job?>(null)}
    DisposableEffect(requestOwner){onDispose{activeRequest?.cancel()}}

    fun changeAuthorization(pending:PendingGraphAuthorization){
        if(busy)return
        val snapshot=report
        val nodes=snapshot?.optJSONArray("nodes")?:JSONArray()
        val node=(0 until nodes.length()).map{nodes.getJSONObject(it)}.firstOrNull{it.optString("id")==pending.node}
        if(snapshot==null || node==null || pending.workspace!=workspace || snapshot.optString("workspace_id")!=pending.workspace ||
            snapshot.optString("actor_id")!=pending.actor || snapshot.optString("id")!=pending.root ||
            snapshot.optString("graph_digest")!=pending.digest || snapshot.optString("state")!="bound" ||
            node.optString("action")!=pending.action || pending.action !in setOf("tool","knowledge") ||
            node.optString("objective")!=pending.objective || node.optString("tool")!=pending.tool ||
            node.optString("input")!=pending.input || node.optJSONArray("after")?.toString()!=pending.after ||
            pending.operation !in setOf("authorize_nodes","revoke_node_authorization")){
            notice="The reviewed graph changed. Refresh it before authorizing this node."
            return
        }
        busy=true;report=null;reviewedBody=null;stopping=null
        notice="Updating graph authorization…"
        activeRequest=scope.launch{
            try{
                require(api.approvalIdentity()==pending.actor)
                currentCoroutineContext().ensureActive()
                if(currentRequestOwner!==requestOwner)return@launch
                val body=JSONObject().put("operation",pending.operation).put("id",pending.root)
                    .put("graph_root",pending.root).put("graph_digest",pending.digest).put("consent",true)
                if(pending.operation=="authorize_nodes")body.put("graph_nodes",JSONArray().put(pending.node))
                else body.put("graph_node",pending.node)
                val result=JSONObject(api.templateCommand(pending.workspace,pending.actor,"routes",body))
                currentCoroutineContext().ensureActive()
                if(currentRequestOwner!==requestOwner)return@launch
                require(result.getString("workspace_id")==pending.workspace && result.getString("actor_id")==pending.actor &&
                    result.getString("id")==pending.root && result.getString("graph_digest")==pending.digest &&
                    result.getString("operation")==pending.operation)
                if(pending.operation=="authorize_nodes"){
                    val granted=result.getJSONArray("graph_nodes")
                    require(granted.length()==1 && granted.getString(0)==pending.node)
                }else require(result.getString("graph_node")==pending.node)
                val refreshed=result.getJSONArray("nodes")
                require((0 until refreshed.length()).any{refreshed.getJSONObject(it).getString("id")==pending.node})
                require(api.approvalIdentity()==pending.actor)
                currentCoroutineContext().ensureActive()
                if(currentRequestOwner!==requestOwner)return@launch
                report=result
                notice="Graph authorization state refreshed from the server."
            }catch(e:CancellationException){throw e}
            catch(_:Exception){
                if(currentRequestOwner===requestOwner)notice="Authorization outcome is not confirmed. Refresh history and reopen the graph before another action."
            }finally{if(currentRequestOwner===requestOwner)busy=false}
        }
    }

    fun send(action:String,digest:String?=null,root:String?=null,graphRoot:String?=null,node:String?=null,planDigest:String?=null,
        requestId:String?=null,mediaRoute:JSONObject?=null,mediaSource:String?=null,mediaCaptionSource:String?=null){
        stopping=null
        if(busy)return
        busy=true
        val previous=report
        val savedReview=reviewedBody
        val savedEndpoint=reviewedEndpoint
        reviewedBody=null
        report=null
        notice="Contacting workspace…"
        activeRequest=scope.launch {
            try {
                val actor=api.approvalIdentity()
                currentCoroutineContext().ensureActive()
                if(currentRequestOwner!==requestOwner)return@launch
                if(root!=null || graphRoot!=null || digest!=null){
                    val snapshot=checkNotNull(previous)
                    require(snapshot.getString("actor_id")==actor && snapshot.getString("workspace_id")==workspace)
                }
                if(graphRoot!=null && node!=null && planDigest!=null){
                    val snapshot=checkNotNull(previous)
                    val nodes=snapshot.optJSONArray("nodes")?:JSONArray()
                    require(snapshot.getString("graph_digest")==planDigest &&
                        ((snapshot.optString("id")==graphRoot && (0 until nodes.length()).any{nodes.getJSONObject(it).getString("id")==node}) ||
                        (snapshot.optString("graph_root")==graphRoot && snapshot.optString("graph_node")==node)))
                }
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
                if(digest!=null){
                    val snapshot=checkNotNull(previous)
                    val candidates=snapshot.optJSONArray("routes")?:JSONArray()
                    require(snapshot.optString("decision")==digest ||
                        (0 until candidates.length()).any{candidates.getJSONObject(it).optString("decision")==digest})
                    body=JSONObject(checkNotNull(savedReview))
                    require(body.getString("id")==id && (!body.has("workspace_id") || body.getString("workspace_id")==workspace))
                    body.put("operation","submit").put("decision",digest).put("consent",true)
                    endpoint=savedEndpoint
                }
                val result=JSONObject(api.templateCommand(workspace,actor,endpoint,body))
                currentCoroutineContext().ensureActive()
                if(currentRequestOwner!==requestOwner)return@launch
                require(result.getString("id")==id && result.getString("workspace_id")==workspace &&
                    result.getString("actor_id")==actor)
                require(api.approvalIdentity()==actor)
                currentCoroutineContext().ensureActive()
                if(currentRequestOwner!==requestOwner)return@launch
                if(graphRoot!=null && node!=null && planDigest!=null){
                    require(result.getString("graph_digest")==planDigest && result.getString("graph_node")==node &&
                        (action=="cancel_node" || action=="cancel_branch" || result.getString("graph_root")==graphRoot))
                }
                if(action=="bind_graph")require(result.getString("graph_digest")==planDigest)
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
                    require(result.optString("decision")==digest)
                    notice=id+" · "+result.optString("state")+". Open run history for activity and cancellation."
                }
            }catch(e:CancellationException){throw e}
            catch(_:Exception){if(currentRequestOwner===requestOwner)notice="Route unavailable or changed. Read history before resubmitting."}
            finally{if(currentRequestOwner===requestOwner)busy=false}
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
                Text("Binding a plan grants no execution permission. You may separately authorize the displayed fixed input of a pure tool or knowledge node. Model and media operations need their own exact review.")
                repeat(nodes.length()){i->
                    val n=nodes.getJSONObject(i)
                    Text(n.getString("id")+" · "+n.getString("action")+" · "+
                        (if(!n.isNull("status_label"))n.getString("status_label") else graphStateLabel(n.optString("execution_status",n.getString("state")))))
                    Text("Authorization: "+graphStateLabel(n.optString("authorization_status",n.optString("auto_authorization_state","not_authorized"))))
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
                    if(!n.isNull("status_reason"))Text(n.getString("status_reason"))
                    if(view.optString("state")=="bound" && n.optString("action") in setOf("tool","knowledge") &&
                        !n.isNull("tool") && !n.isNull("input")){
                        val authorized=n.optBoolean("auto_authorized")
                        if(authorized || n.isNull("job_id")){
                            Button({
                                pendingGraphAuthorization=PendingGraphAuthorization(
                                    if(authorized)"revoke_node_authorization" else "authorize_nodes",
                                    view.getString("workspace_id"),view.getString("actor_id"),view.getString("id"),
                                    n.getString("id"),view.getString("graph_digest"),n.getString("action"),
                                    n.getString("objective"),n.getString("tool"),n.getString("input"),n.getJSONArray("after").toString())
                            },enabled=!busy){Text(if(authorized)"Revoke node authorization" else "Authorize this exact fixed input")}
                        }
                    }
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
    pendingGraphAuthorization?.let { pending ->
        AlertDialog(
            onDismissRequest={pendingGraphAuthorization=null},
            title={Text(if(pending.operation=="authorize_nodes")"Authorize exact node?" else "Revoke node authorization?")},
            text={
                Column(Modifier.heightIn(max=420.dp).verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
                    Text(pending.node+" · "+pending.action+" · "+pending.tool)
                    SelectionContainer { Text(pending.objective) }
                    Text("Dependencies: "+pending.after)
                    Text(if(pending.operation=="authorize_nodes")
                        "Allow this fixed input to run when its approved dependencies and resources are ready. This grants no model, media or external-action permission."
                        else "Revoke this graph node's authorization. Work already in flight may still settle or require reconciliation.")
                    Text("Exact fixed input")
                    SelectionContainer { Text(pending.input) }
                    SelectionContainer { Text("Workspace: "+pending.workspace+"\nObjective: "+pending.root+"\nGraph digest: "+pending.digest) }
                }
            },
            confirmButton={
                TextButton(onClick={
                    pendingGraphAuthorization=null
                    changeAuthorization(pending)
                },enabled=!busy){Text(if(pending.operation=="authorize_nodes")"Confirm authorization" else "Confirm revocation")}
            },
            dismissButton={TextButton(onClick={pendingGraphAuthorization=null}){Text("Cancel")}}
        )
    }
}
