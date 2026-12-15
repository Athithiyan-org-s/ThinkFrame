package com.thinkframe.mobile

import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import org.json.JSONObject
import java.util.UUID

@Composable
fun BillingPanel(api:NativeApi,workspace:String){
    WorkspaceEntitlements(api,workspace)
    val scope=rememberCoroutineScope()
    var report by remember(workspace){mutableStateOf<JSONObject?>(null)}
    var terms by remember(workspace){mutableStateOf<JSONObject?>(null)}
    var label by remember{mutableStateOf("")}
    var tax by remember{mutableStateOf("")}
    var rate by remember{mutableStateOf("")}
    var busy by remember{mutableStateOf(false)}
    var expanded by remember{mutableStateOf(false)}
    var details by remember{mutableStateOf(false)}
    var notice by remember{mutableStateOf("")}
    fun load(offer:JSONObject?=null){
        if(busy)return
        busy=true
        val prior=report
        scope.launch{
            try{
                val actor=api.approvalIdentity()
                val body=JSONObject()
                if(offer!=null){
                    require(prior!=null&&prior.getString("actor_id")==actor)
                    val change=JSONObject(offer.getJSONObject("change").toString())
                        .put("id",UUID.randomUUID().toString()).put("revision",prior.getInt("revision")).put("consent",true)
                    if(change.getString("action")=="subscribe"){
                        change.put("tax_label",label).put("tax_bps",tax.toInt()).put("rate_minor",rate.toInt())
                    }
                    body.put("change",change)
                }
                val result=JSONObject(api.templateCommand(workspace,actor,"billing",body))
                require(result.getString("actor_id")==actor && result.getString("workspace_id")==workspace &&
                    !result.getBoolean("payments_enabled"))
                report=result
                notice=if(offer==null)"Ledger loaded." else "Internal decision recorded."
            }catch(e:CancellationException){throw e}
            catch(_:Exception){report=null;notice="Action unconfirmed. Refresh before submitting a change."}
            finally{terms=null;busy=false}
        }
    }
    TextButton({load()},enabled=!busy){Text("Refresh internal plans and invoices")}
    Text(notice)
    report?.let{ current->
        Text("Internal allocation only. No payment is due. Prepare seat estimates under Statements.")
        Text("Revision "+current.getInt("revision")+" · Active members "+current.getInt("members"))
        Text(if(current.getBoolean("entitled"))"Internal invoicing enabled" else "Internal invoicing inactive")
        TextButton({details=!details}){Text("Terms, invoices and administrative history")}
        if(details)SelectionContainer{Text(JSONObject(current.toString()).apply{remove("actions")}.toString(2))}
        if(current.getBoolean("can_edit")){
            TextButton({expanded=true},enabled=!busy){Text("Choose a decision")}
            DropdownMenu(expanded=expanded,onDismissRequest={expanded=false}){
                val offers=current.getJSONArray("actions")
                repeat(offers.length()){i->
                    val offer=offers.getJSONObject(i)
                    DropdownMenuItem(text={Text(offer.getString("label"))},onClick={
                        terms=offer;expanded=false;tax="";label="";rate=""
                    })
                }
            }
            terms?.let{ offer->
                Text(offer.getString("label"))
                if(offer.getJSONObject("change").getString("action")=="subscribe"){
                    OutlinedTextField(label,{label=it},label={Text("Tax label")},enabled=!busy)
                    OutlinedTextField(tax,{tax=it},label={Text("Tax basis points")},enabled=!busy)
                    OutlinedTextField(rate,{rate=it},label={Text("Minor units per million tokens")},enabled=!busy)
                }
                Button({load(offer)},enabled=!busy){Text("Confirm internal decision")}
            }
        }
    }
}
