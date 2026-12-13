package com.thinkframe.mobile

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import org.json.JSONObject
import java.util.UUID

private fun JSONObject.uuid(name:String)=UUID.fromString(getString(name)).toString()
private fun JSONObject.records(name:String,max:Int):List<JSONObject>{
    val array=getJSONArray(name)
    require(array.length()<=max)
    return List(array.length()){array.getJSONObject(it)}
}

private data class BoardPage(val actor:String,val projects:List<JSONObject>,val members:List<String>,
                             val tasks:List<JSONObject>,val shared:List<JSONObject>)

private fun page(data:JSONObject,actor:String,workspace:String,board:String?):BoardPage{
    val projects=data.records("boards",100)
    require(projects.distinctBy{it.uuid("id")}.size==projects.size)
    if(board==null)return BoardPage(actor,projects,emptyList(),emptyList(),emptyList())
    val project=projects.single()
    require(project.uuid("id")==board)
    val people=data.getJSONArray("members")
    require(people.length()<=25)
    val members=List(people.length()){UUID.fromString(people.getString(it)).toString()}
    require(actor in members && project.uuid("owner_id") in members)
    val tasks=data.records("tasks",100)
    val shared=data.records("artifacts",20)
    require(tasks.all{it.uuid("assigned") in members})
    require(shared.all{it.uuid("workspace_id")==workspace && it.uuid("actor_id") in members && it.getString("kind")=="artifact"})
    return BoardPage(actor,projects,members,tasks,shared)
}

@Composable
fun Boards(api:NativeApi,workspace:String,back:()->Unit){
    val scope=rememberCoroutineScope()
    var view by remember(workspace){mutableStateOf<BoardPage?>(null)}
    var busy by remember(workspace){mutableStateOf(false)}
    var notice by remember(workspace){mutableStateOf("")}
    var title by remember(workspace){mutableStateOf("")}
    var person by remember(workspace){mutableStateOf("")}
    var choose by remember(workspace){mutableStateOf(false)}
    fun load(id:String?=null,action:String="read",body:JSONObject=JSONObject()){
        if(busy)return
        val previous=view
        busy=true;view=null;notice="";choose=false
        scope.launch{
            try{
                val actor=previous?.actor?:api.approvalIdentity()
                body.put("operation","board").put("action",if(id==null)"list" else action)
                if(id!=null)body.put("board",id)
                if(action!="read")body.put("revision",checkNotNull(previous).projects.single().getInt("revision"))
                val result=page(api.artifactRequest(workspace,actor,body),actor,workspace,id)
                title="";person=actor;view=result
                if(result.projects.isEmpty())notice="No shared projects."
            }catch(e:CancellationException){throw e}
            catch(_:Exception){notice="Project unavailable or change unconfirmed. Reload all projects."}
            finally{busy=false}
        }
    }
    LaunchedEffect(workspace){load()}
    LazyColumn(verticalArrangement=Arrangement.spacedBy(8.dp)){
        item{
            Row{
                TextButton(back,enabled=!busy){Text("Back")}
                OutlinedButton({load()},enabled=!busy){Text("All projects")}
            }
            if(busy)LinearProgressIndicator()
            if(notice.isNotEmpty())Text(notice)
        }
        view?.let { data ->
            if(data.members.isEmpty()){
                items(data.projects){ project ->
                    Button({load(project.uuid("id"))}){Text(project.getString("name"))}
                }
            }else{
                val project=data.projects.single()
                val board=project.uuid("id")
                item{
                    Text(project.getString("name"),style=MaterialTheme.typography.titleLarge)
                    TextButton({load(board)}){Text("Refresh")}
                    OutlinedTextField(title,{if(it.length<=200)title=it},label={Text("New task")})
                    Box{
                        TextButton({choose=true}){Text(if(person==data.actor)"Assigned to me" else person)}
                        DropdownMenu(expanded=choose,onDismissRequest={choose=false}){
                            data.members.forEach{ member ->
                                DropdownMenuItem(text={Text(if(member==data.actor)"Me" else member)},
                                    onClick={person=member;choose=false})
                            }
                        }
                    }
                    Button({load(board,"task",JSONObject().put("title",title).put("person",person))},
                        enabled=title.isNotBlank()){Text("Add task")}
                }
                items(data.tasks){ work ->
                    val assigned=work.uuid("assigned")
                    Text(work.getString("title")+" · "+work.getString("state"))
                    Text(if(assigned==data.actor)"Me" else assigned)
                    if(!work.isNull("due"))Text("Due "+work.getString("due"))
                    if(assigned==data.actor||project.uuid("owner_id")==data.actor){
                        Row{
                            listOf("planned","active","done").filter{it!=work.getString("state")}.forEach{ state ->
                                TextButton({load(board,"move",JSONObject().put("item",work.uuid("id")).put("state",state))}){
                                    Text("Move to "+state)
                                }
                            }
                        }
                    }
                }
                item{Text("Shared versions",style=MaterialTheme.typography.titleMedium)}
                items(data.shared){ artifact ->
                    val content=artifact.getJSONObject("content")
                    Text(artifact.getString("title")+" · v"+artifact.getInt("revision"))
                    Text(content.getString("studio")+" · "+artifact.uuid("actor_id"))
                    SelectionContainer{Text(content.getString("text"))}
                }
            }
        }
    }
}
