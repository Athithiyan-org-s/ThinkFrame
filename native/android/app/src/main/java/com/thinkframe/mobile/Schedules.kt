package com.thinkframe.mobile

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.util.UUID

@Composable
fun Schedules(api:NativeApi,workspace:String){
    val scope=rememberCoroutineScope()
    var draft by remember{mutableStateOf("")}
    var items by remember{mutableStateOf(emptyList<JSONObject>())}
    var actor by remember{mutableStateOf<String?>(null)}
    var busy by remember{mutableStateOf(false)}
    var notice by remember{mutableStateOf("")}
    var decision by remember{mutableStateOf<JSONObject?>(null)}

    fun send(body:JSONObject){
        if(busy)return
        busy=true;items=emptyList();notice=""
        scope.launch{
            try{
                val user=api.approvalIdentity()
                require(actor==null||actor==user)
                actor=user
                val raw=api.templateCommand(workspace,user,"schedules",body)
                val action=body.getString("operation")
                val rows=if(action=="list"){
                    val list=JSONArray(raw)
                    require(list.length()<=20)
                    List(list.length()){list.getJSONObject(it)}
                }else listOf(JSONObject(raw))
                rows.forEach{row->
                    require(row.getString("workspace_id")==workspace&&row.getString("actor_id")==user)
                    val id=UUID.fromString(row.getString("id")).toString()
                    if(action=="trigger"){
                        require(row.getString("kind")=="workflow_run"&&row.getString("resource_id")==id)
                        notice="Workflow job "+id
                        return@launch
                    }
                    require(action=="list"||body.getString("id")==id)
                    row.getString("title");row.getString("state");row.getString("trigger_kind")
                    require(row.getInt("revision")>0)
                }
                items=rows
                if(action=="create")draft=""
                if(rows.isEmpty())notice="No schedules."
            }catch(e:CancellationException){throw e}
            catch(_:Exception){notice="Unconfirmed. Refresh schedules and jobs before retrying. "+body.optString("id")}
            finally{busy=false}
        }
    }

    fun change(row:JSONObject,action:String){
        val values=JSONObject().put("operation",action).put("id",row.getString("id"))
        if(action=="trigger")values.put("event_id",UUID.randomUUID().toString())
        else values.put("revision",row.getInt("revision"))
        if(action=="halt")values.put("consent",true)
        decision=values
    }

    decision?.let{ cmd ->
        AlertDialog(onDismissRequest={decision=null},title={Text(if(cmd.optBoolean("objective_consent"))
            "Authorize recurring tools and local objectives" else "Confirm schedule action")},
            text={Column(Modifier.verticalScroll(rememberScrollState())){
                if(cmd.optString("operation")=="halt")Text("Stop every run permanently and request cancellation of outstanding jobs. Completed results remain.")
                else Text("Queued jobs remain. Each objective consumes capacity. Copies may remain after source removal.")
                SelectionContainer{Text(cmd.toString(2))}
            }},confirmButton={TextButton({decision=null;send(cmd)},enabled=!busy){Text("Confirm")}},
            dismissButton={TextButton({decision=null}){Text("Cancel")}})
    }
    LazyColumn(verticalArrangement=Arrangement.spacedBy(8.dp)){
        item{
            Text("Local workflow schedules",style=MaterialTheme.typography.titleMedium)
            Text("Paste a JSON object with title, plan, trigger_kind (interval or webhook), max_runs (1–100) and interval_minutes (15–1440 for intervals). Optional objective_node and objective authorize local inference. Branches may copy earlier outputs. Schedules expire after seven days.")
            OutlinedTextField(draft,{draft=it},minLines=5,maxLines=20,enabled=!busy,label={Text("Schedule JSON")})
            Button({
                try{
                    val cmd=JSONObject(draft)
                    val allowed=setOf("title","plan","trigger_kind","interval_minutes","max_runs","objective_node","objective","branches","answer_tool")
                    require(cmd.keys().asSequence().all{it in allowed}&&cmd.has("plan"))
                    decision=cmd.put("id",UUID.randomUUID().toString()).put("operation","create").put("consent",true)
                        .put("objective_consent",cmd.has("objective"))
                }catch(_:Exception){notice="Use a definition without identity, consent or receipt fields."}
            },enabled=!busy&&draft.toByteArray().size in 1..48000){Text("Review recurring authorization")}
            OutlinedButton({send(JSONObject().put("operation","list"))},enabled=!busy){Text("Refresh schedules")}
            if(busy)LinearProgressIndicator()
            if(notice.isNotEmpty())SelectionContainer{Text(notice)}
        }
        items(items){ row ->
            val state=row.getString("state")
            Text(row.getString("title")+" · "+state)
            SelectionContainer{Text(row.toString(2))}
            TextButton({change(row,"halt")},enabled=!busy){Text("Stop schedule and outstanding jobs")}
            if(state=="active"||state=="paused"){
                val next=if(state=="active")"pause" else "resume"
                TextButton({change(row,next)},enabled=!busy){Text(next)}
                TextButton({change(row,"revoke")},enabled=!busy){Text("Revoke future runs")}
                if(state=="active"&&row.getString("trigger_kind")=="webhook"){
                    TextButton({change(row,"trigger")},enabled=!busy){Text("Trigger once")}
                }
            }
        }
    }
}
