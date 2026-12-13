package com.thinkframe.mobile

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.*
import androidx.compose.runtime.*
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch

data class IndexEntry(val id:String,val actor:String,val stamp:String,val count:Int,val revision:Int,
                      val title:String,val preview:String,val pinned:Boolean,val archived:Boolean,val objective:Boolean)

@Composable
fun ConversationIndex(api:NativeApi,workspace:String,enabled:Boolean,open:(String,Boolean)->Unit){
    val scope=rememberCoroutineScope()
    var expanded by remember(workspace){mutableStateOf(false)}
    var busy by remember(workspace){mutableStateOf(false)}
    var query by remember(workspace){mutableStateOf("")}
    var archived by remember(workspace){mutableStateOf(false)}
    var rows by remember(workspace){mutableStateOf(emptyList<IndexEntry>())}
    var selected by remember(workspace){mutableStateOf<IndexEntry?>(null)}
    var title by remember(workspace){mutableStateOf("")}
    var pin by remember(workspace){mutableStateOf(false)}
    var archive by remember(workspace){mutableStateOf(false)}
    var group by remember(workspace){mutableStateOf(false)}
    var notice by remember(workspace){mutableStateOf("")}
    val ready=enabled&&!busy
    fun clear(){rows=emptyList();selected=null;notice=""}
    fun perform(edit:IndexEntry?=null){
        if(!ready)return
        scope.launch {
            busy=true;clear()
            try {
                if(edit==null){
                    rows=api.searchIndex(workspace,query,archived)
                    notice=rows.size.toString()+" results · up to 100 turns"
                }else{
                    api.updateIndex(workspace,edit,title,pin,archive,group)
                    notice="Changes saved. Search again to view current labels."
                }
            }catch(e:CancellationException){throw e}
            catch(_:Exception){notice="Operation unconfirmed. Search again before editing."}
            finally{busy=false}
        }
    }
    Column {
        OutlinedButton({clear();expanded=!expanded},enabled=ready){Text(if(expanded)"Close search" else "Search and organize conversations")}
        if(expanded){
            OutlinedTextField(query,{if(it.length<=100){query=it;clear()}},enabled=ready,label={Text("Title, prompt or ID")})
            Row{Checkbox(archived,{archived=it;clear()},enabled=ready);Text("Archived only")}
            Button({perform()},enabled=ready){Text("Search retained turns")}
            if(notice.isNotEmpty())Text(notice)
            val entry=selected
            if(entry!=null){
                Text(entry.preview)
                OutlinedTextField(title,{if(it.length<=100)title=it},enabled=ready,label={Text("Title")})
                Row{Checkbox(pin,{pin=it},enabled=ready);Text("Pin")}
                Row{Checkbox(archive,{archive=it},enabled=ready);Text("Archive")}
                if(entry.count>1)Row{
                    Checkbox(group,{group=it},enabled=ready)
                    Text("Apply all changes to "+entry.count+" retained turns including hidden results")
                }
                Button({perform(entry)},enabled=ready){Text("Save changes")}
                TextButton({selected=null},enabled=ready){Text("Cancel editing")}
            }else rows.forEach { row ->
                Text((if(row.pinned)"★ " else "")+row.title.ifEmpty{row.preview})
                TextButton({clear();expanded=false;open(row.id,false)},enabled=ready){Text("Open conversation")}
                if(row.objective)TextButton({clear();expanded=false;open(row.id,true)},enabled=ready){Text("Open objective")}
                TextButton({
                    selected=row;pin=row.pinned;archive=row.archived;title=row.title;group=false
                },enabled=ready){Text("Edit labels")}
            }
        }
    }
}
