package com.thinkframe.mobile

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import org.json.JSONObject
import java.util.UUID

@Composable
fun Installations(api:NativeApi,workspace:String,kind:String){
    val scope=rememberCoroutineScope()
    var query by remember{mutableStateOf("")}
    var action by remember{mutableStateOf("catalog")}
    var view by remember{mutableStateOf<JSONObject?>(null)}
    var confirm by remember{mutableStateOf<JSONObject?>(null)}
    var offset by remember{mutableStateOf(0)}
    var busy by remember{mutableStateOf(false)}
    var notice by remember{mutableStateOf("")}
    var expanded by remember{mutableStateOf(false)}
    var show by remember{mutableStateOf(-1)}
    var history by remember{mutableStateOf(false)}
    fun request(mode:String,start:Int=0,change:JSONObject?=null){
        if(busy)return
        busy=true;show=-1
        scope.launch{
            try{
                val user=api.approvalIdentity()
                val body=JSONObject().put("operation","installations").put("kind",kind).put("query",query)
                    .put("action",mode).put("offset",start)
                if(change!=null){
                    require(view?.getString("actor_id")==user)
                    val copy=JSONObject(change.toString()).put("consent",true).put("id",UUID.randomUUID().toString())
                    if(!copy.has("copy_id"))copy.put("copy_id",UUID.randomUUID().toString())
                    body.put("change",copy)
                }
                val data=JSONObject(api.templateCommand(workspace,user,"library",body))
                require(data.getString("workspace_id")==workspace && data.getString("actor_id")==user &&
                    data.getString("kind")==kind && data.getJSONArray("entries").length()<=10)
                view=data;offset=start;action=mode
                notice=if(change!=null)"Saved. Refresh My versions." else "Workspace results"
            }catch(e:CancellationException){throw e}
            catch(_:Exception){view=null;notice="Listing unavailable or changed. Refresh installations."}
            finally{busy=false}
        }
    }
    TextButton({expanded=!expanded},enabled=!busy){Text("Search and manage installations")}
    if(expanded)Column{
        Text("No permissions or credentials transfer. Detach preserves local versions. Uninstall removes unchanged copies.")
        OutlinedTextField(query,{if(it.length<=80){query=it;view=null;show=-1}},enabled=!busy,label={Text("Title, project or copy ID")})
        TextButton({request("catalog")},enabled=!busy){Text("Search published templates")}
        TextButton({request("installed")},enabled=!busy){Text("My installations")}
        Text(notice)
        view?.let{ result->
            val rows=result.getJSONArray("entries")
            if(rows.length()==0)Text("No matches")
            repeat(rows.length()){i->
                val row=rows.getJSONObject(i)
                val title=row.optJSONObject("publication")?.optString("title") ?: row.optJSONObject("installation")?.optString("copy_id") ?: "Template"
                TextButton({show=if(show==i)-1 else i},enabled=!busy){Text(title+" · "+row.getString("compatibility"))}
                if(show==i){
                    SelectionContainer{Text(row.toString(2))}
                    val actions=row.getJSONArray("actions")
                    repeat(actions.length()){j->
                        val offer=actions.getJSONObject(j)
                        Button({confirm=offer},enabled=!busy&&!row.getBoolean("grants_inherited")){
                            Text(offer.getString("operation")+" v"+offer.getInt("source_revision"))
                        }
                    }
                }
            }
            if(offset>0)TextButton({request(action,offset-10)},enabled=!busy){Text("Previous")}
            if(rows.length()==10&&offset<30000)TextButton({request(action,offset+10)},enabled=!busy){Text("Next")}
            TextButton({history=!history}){Text("Installation history")}
            if(history)SelectionContainer{Text(result.getJSONArray("history").toString(2))}
        }
        confirm?.let{ offer->
            AlertDialog(onDismissRequest={confirm=null},title={Text("Confirm "+offer.getString("operation"))},
                text={Text("Apply the reviewed revision to your private library?")},
                confirmButton={TextButton({confirm=null;request(action,offset,offer)}){Text("Confirm")}},
                dismissButton={TextButton({confirm=null}){Text("Cancel")}})
        }
    }
}
