package com.thinkframe.mobile

import android.content.Intent
import android.net.Uri
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import org.json.JSONObject

private data class Link(val actor:String,val researcher:String,val revision:Int)

@Composable
fun ResearcherWorks(api:NativeApi,workspace:String,enabled:Boolean,select:(String)->Unit){
    val context=LocalContext.current
    val scope=rememberCoroutineScope()
    var link by remember{mutableStateOf<Link?>(null)}
    var works by remember{mutableStateOf(emptyList<Pair<String,String>>())}
    var notice by remember{mutableStateOf("")}
    var busy by remember{mutableStateOf(false)}
    val ready=enabled&&!busy
    fun load(previous:Link?){
        if(!ready)return
        busy=true;link=null;notice="";works=emptyList()
        scope.launch{
            try{
                val actor=api.approvalIdentity()
                val command=JSONObject().put("operation","status")
                if(previous!=null){
                    require(previous.actor==actor)
                    command.put("operation","works").put("revision",previous.revision)
                }
                val response=JSONObject(api.templateCommand(workspace,actor,"orcid",command))
                require(response.getString("workspace_id")==workspace && response.getString("actor_id")==actor &&
                    api.approvalIdentity()==actor)
                if(response.isNull("researcher")){
                    notice="No linked researcher."
                    return@launch
                }
                val current=Link(actor,response.getString("researcher"),response.getInt("revision"))
                if(previous!=null){
                    require(current==previous)
                    val records=response.getJSONArray("works")
                    require(records.length()<=10)
                    works=List(records.length()){ index ->
                        val record=records.getJSONObject(index)
                        val title=record.getString("title")
                        val doi=record.getString("doi")
                        require(title.length in 1..480&&doi.length in 1..173)
                        title to doi
                    }
                    if(works.isEmpty())notice="No supported public DOI records returned."
                }
                link=current
            }catch(e:CancellationException){throw e}
            catch(_:Exception){notice="Could not load researcher information. Refresh the link."}
            finally{busy=false}
        }
    }
    api.integrationLink()?.let{url->
        TextButton({
            try{context.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse(url)).addCategory(Intent.CATEGORY_BROWSABLE))}
            catch(_:Exception){notice="Unable to open integrations."}
        },enabled=ready){Text("Manage ORCID in the same browser account and workspace")}
    }
    TextButton({load(null)},enabled=ready){Text("Refresh researcher identity")}
    link?.let{row->
        Text(row.researcher)
        TextButton({load(row)},enabled=ready){Text("Request public DOIs from ORCID")}
        works.forEach{(title,doi)->
            Text(title)
            TextButton({select(doi)},enabled=ready){Text("Select "+doi)}
        }
    }
    if(notice.isNotEmpty())Text(notice)
}
