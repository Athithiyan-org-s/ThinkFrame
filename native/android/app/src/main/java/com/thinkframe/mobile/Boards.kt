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
                             val tasks:List<JSONObject>,val shared:List<JSONObject>,
                             val edits:List<JSONObject> = emptyList())

private data class Decision(val message:String,val apply:()->Unit)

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
    val edits=if(data.isNull("edits"))emptyList() else data.records("edits",12)
    require(edits.all{it.uuid("author") in members && it.uuid("proposer") in members &&
        actor in listOf(it.uuid("author"),it.uuid("proposer"))})
    return BoardPage(actor,projects,members,tasks,shared,edits)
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
    var name by remember(workspace){mutableStateOf("")}
    var memberId by remember(workspace){mutableStateOf("")}
    var due by remember(workspace){mutableStateOf("")}
    var pending by remember(workspace){mutableStateOf<Decision?>(null)}
    var library by remember(workspace){mutableStateOf(emptyList<JSONObject>())}
    var offset by remember(workspace){mutableStateOf(0)}
    fun browse(actor:String,start:Int){
        if(busy)return
        busy=true;notice="";library=emptyList()
        scope.launch{
            try{
                val rows=api.studioAssets(workspace,JSONObject().put("operation","browse").put("offset",start))
                require(rows.all{it.uuid("actor_id")==actor})
                offset=start;library=rows
                if(rows.isEmpty())notice="No more saved versions."
            }catch(e:CancellationException){throw e}
            catch(_:Exception){notice="Private library unavailable."}
            finally{busy=false}
        }
    }
    fun load(id:String?=null,action:String="read",body:JSONObject=JSONObject()){
        if(busy)return
        val previous=view;library=emptyList();offset=0;pending=null
        busy=true;view=null;notice="";choose=false
        scope.launch{
            try{
                val actor=previous?.actor?:api.approvalIdentity()
                body.put("operation","board").put("action",if(id==null)"list" else action)
                if(id!=null)body.put("board",id)
                if(action!="read"&&action!="create")body.put("revision",checkNotNull(previous).projects.single().getInt("revision"))
                val result=page(api.artifactRequest(workspace,actor,body),actor,workspace,if(action=="delete")null else id)
                memberId="";due=""
                name=if(result.members.isEmpty())"" else result.projects.single().getString("name")
                title="";person=actor;view=result
                if(result.projects.isEmpty())notice="No shared projects."
            }catch(e:CancellationException){throw e}
            catch(_:Exception){notice="Project unavailable or change unconfirmed. Reload all projects."}
            finally{busy=false}
        }
    }
    pending?.let{decision->
        AlertDialog(onDismissRequest={pending=null},title={Text("Confirm project change")},
            text={Text(decision.message)},confirmButton={TextButton({pending=null;decision.apply()},enabled=!busy){Text("Confirm")}},
            dismissButton={TextButton({pending=null}){Text("Cancel")}})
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
                item{
                    OutlinedTextField(name,{if(it.length<=80)name=it},label={Text("Project name")})
                    Button({load(UUID.randomUUID().toString(),"create",JSONObject().put("title",name))},enabled=name.isNotBlank()&&!busy){
                        Text("Create project")
                    }
                }
                items(data.projects){ project ->
                    Button({load(project.uuid("id"))}){Text(project.getString("name"))}
                }
            }else{
                val project=data.projects.single()
                val board=project.uuid("id")
                val owner=project.uuid("owner_id")==data.actor
                fun confirm(message:String,action:String,fields:JSONObject){
                    pending=Decision(message){load(board,action,fields)}
                }
                item{
                    Text(project.getString("name"),style=MaterialTheme.typography.titleLarge)
                    TextButton({load(board)}){Text("Refresh")}
                    if(owner){
                        OutlinedTextField(name,{if(it.length<=80)name=it},label={Text("Project name")})
                        TextButton({load(board,"rename",JSONObject().put("title",name))},enabled=name.isNotBlank()&&!busy){Text("Rename")}
                        OutlinedTextField(memberId,{memberId=it.trim()},label={Text("Workspace member UUID")})
                        TextButton({
                            confirm("Give "+memberId+" access to all tasks and shared versions?","add",JSONObject().put("person",memberId))
                        },enabled=!busy&&runCatching{UUID.fromString(memberId).toString()==memberId.lowercase()}.getOrDefault(false)){Text("Add member")}
                        data.members.filter{it!=data.actor}.forEach{ member ->
                            TextButton({confirm("Remove this member and their shared versions? Their tasks return to you.",
                                "remove",JSONObject().put("person",member))}){Text("Remove "+member)}
                        }
                    }
                    OutlinedTextField(due,{if(it.length<=10)due=it},label={Text("Optional due date YYYY-MM-DD")})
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
                    Button({load(board,"task",JSONObject().put("title",title).put("person",person).apply{if(due.isNotBlank())put("due",due)})},
                        enabled=title.isNotBlank()){Text("Add task")}
                }
                items(data.tasks){ work ->
                    val assigned=work.uuid("assigned")
                    Text(work.getString("title")+" · "+work.getString("state"))
                    Text(if(assigned==data.actor)"Me" else assigned)
                    if(!work.isNull("due"))Text("Due "+work.getString("due"))
                    if(assigned==data.actor||project.uuid("owner_id")==data.actor){
                        TextButton({confirm("Discard "+work.getString("title")+"?","discard",JSONObject().put("item",work.uuid("id")))}){Text("Discard task")}
                        Row{
                            listOf("planned","active","done").filter{it!=work.getString("state")}.forEach{ state ->
                                TextButton({load(board,"move",JSONObject().put("item",work.uuid("id")).put("state",state))}){
                                    Text("Move to "+state)
                                }
                            }
                        }
                    }
                }
                item{OutlinedButton({browse(data.actor,0)},enabled=!busy){Text("Browse my private versions")}}
                items(library){ row ->
                    Text(row.getString("project")+" / "+row.getString("title")+" · v"+row.getInt("revision"))
                    val content=row.getJSONObject("content")
                    Text(content.getString("studio"))
                    SelectionContainer{Text(content.getString("text"))}
                    TextButton({confirm("Share this version, title and project label with current and future members of "+
                        project.getString("name")+"? Copies may persist.","share",
                        JSONObject().put("item",row.uuid("id")).put("version",row.getInt("revision")).put("consent",true))},
                        enabled=!busy){Text("Share this saved version")}
                }
                item{
                    if(offset>0)TextButton({browse(data.actor,offset-30)},enabled=!busy){Text("Previous")}
                    if(library.size==30&&offset<30000)TextButton({browse(data.actor,offset+30)},enabled=!busy){Text("Next")}
                }
                item{Text("Shared versions",style=MaterialTheme.typography.titleMedium)}
                items(data.shared){ artifact ->
                    val content=artifact.getJSONObject("content")
                    Text(artifact.getString("title")+" · v"+artifact.getInt("revision"))
                    Text(content.getString("studio")+" · "+artifact.uuid("actor_id"))
                    SelectionContainer{Text(content.getString("text"))}
                    val author=artifact.uuid("actor_id")
                    val id=artifact.uuid("id")
                    val version=artifact.getInt("revision")
                    val proposals=data.edits.filter{it.uuid("author")==author&&it.uuid("artifact")==id&&it.getInt("version")==version}
                    if(author!=data.actor && proposals.isEmpty()){
                        var editing by remember(board,author,id,version){mutableStateOf(false)}
                        var text by remember(board,author,id,version){mutableStateOf(content.getString("text"))}
                        TextButton({editing=!editing}){Text(if(editing)"Close editor" else "Suggest changes")}
                        if(editing){
                            OutlinedTextField(text,{text=it},minLines=4,maxLines=14,label={Text("Proposed replacement")})
                            TextButton({confirm("Send this proposal to the author? They may share it with the board.","propose",
                                JSONObject().put("item",id).put("person",author).put("version",version)
                                    .put("replacement",text).put("consent",true))},
                                enabled=!busy&&text.isNotBlank()&&text.toByteArray().size<=12000){Text("Propose revision")}
                        }
                    }
                    proposals.forEach{ edit ->
                        Text("Proposed by "+edit.uuid("proposer"))
                        SelectionContainer{Text(edit.getString("replacement"))}
                        val fields=JSONObject().put("item",edit.uuid("id")).put("consent",true)
                        if(author==data.actor)TextButton({confirm("Save this as your next private version and publish to the board? Other proposals close.",
                            "accept",fields)}){Text("Accept and publish")}
                        TextButton({load(board,"dismiss",fields)}){Text(if(author==data.actor)"Reject proposal" else "Withdraw proposal")}
                    }
                    if(owner||author==data.actor)TextButton({confirm("Remove this shared link? Existing copies may remain.",
                        "withdraw",JSONObject().put("person",author).put("item",id))}){Text("Withdraw shared version")}
                }
                if(owner)item{
                    TextButton({confirm("Delete the board, tasks and shared links? Private versions remain.","delete",JSONObject())}){
                        Text("Delete project")
                    }
                }
            }
        }
    }
}
