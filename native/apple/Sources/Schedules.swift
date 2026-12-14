import SwiftUI

struct Schedules: View {
    let api: NativeAPI
    let workspace: UUID
    @State private var draft=""
    @State private var notice=""
    @State private var actor:UUID?
    @State private var busy=false
    @State private var items:[Schedule]=[]
    @State private var pending:Command?
    private struct Command:Identifiable {
        let id=UUID()
        let label:String
        let values:[String:Any]
    }
    private struct Schedule:Identifiable {
        let id:UUID
        let title,state,trigger,json:String
        let revision:Int
    }
    var body:some View {
        Form {
            Section("Schedule a local workflow") {
                Text("Paste a JSON object with title, plan, trigger_kind (interval or webhook), max_runs (1–100) and interval_minutes (15–1440 for intervals). Optional objective_node and objective authorize local inference. Branches may copy earlier outputs. Schedules expire after seven days.")
                TextField("Schedule JSON",text:$draft,axis:.vertical).lineLimit(5...20)
                    .textInputAutocapitalization(.never).autocorrectionDisabled()
                Button("Review recurring authorization"){ review() }.disabled(draft.isEmpty || draft.utf8.count>48000)
                if busy { ProgressView() }
                if !notice.isEmpty { Text(notice).textSelection(.enabled) }
            }
            Section("Schedules and receipts") {
                Button("Refresh schedules"){ send(["operation":"list"]) }
                ForEach(items){ row in
                    DisclosureGroup(row.title+" · "+row.state){
                        Text(verbatim:row.json).textSelection(.enabled)
                        Button("Stop schedule and outstanding jobs",role:.destructive){ change(row,"halt") }
                        if ["active","paused"].contains(row.state){
                            Button(row.state=="active" ? "Pause":"Resume"){ change(row,row.state=="active" ? "pause":"resume") }
                            Button("Revoke future runs",role:.destructive){ change(row,"revoke") }
                            if row.state=="active" && row.trigger=="webhook" {
                                Button("Trigger once"){ change(row,"trigger") }
                            }
                        }
                    }.buttonStyle(.borderless)
                }
            }
        }.disabled(busy).navigationTitle("Schedules")
        .sheet(item:$pending){ request in
            VStack {
                Text(request.label).bold()
                if request.values["operation"] as? String=="halt" {
                    Text("Permanently stop this schedule and request cancellation of outstanding jobs from every run. Completed results remain.")
                }else{Text("Previously queued jobs remain. Each local objective consumes capacity. Authorized copies may remain after source removal.")}
                ScrollView { Text(verbatim:pretty(request.values)).textSelection(.enabled) }
                Button("Confirm"){ pending=nil;send(request.values) }
                Button("Cancel"){pending=nil}
            }.padding()
        }
    }

    private func pretty(_ data:[String:Any])->String{
        guard let bytes=try? JSONSerialization.data(withJSONObject:data,options:[.sortedKeys,.prettyPrinted]) else {return ""}
        return String(decoding:bytes,as:UTF8.self)
    }

    private func review(){
        let allowed:Set<String>=["title","plan","trigger_kind","interval_minutes","max_runs","objective","objective_node","answer_tool","branches"]
        guard var values=(try? JSONSerialization.jsonObject(with:Data(draft.utf8))) as? [String:Any],
              Set(values.keys).isSubset(of:allowed),values["plan"] is [[String:Any]] else {
            notice="Use a schedule definition without identity, consent or receipt fields.";return
        }
        values["operation"]="create";values["id"]=UUID().uuidString.lowercased();values["consent"]=true
        let adaptive=values["objective"] != nil
        values["objective_consent"]=adaptive
        pending=Command(label:adaptive ? "Authorize recurring tools and local objectives":"Authorize recurring tools",values:values)
    }

    private func change(_ row:Schedule,_ action:String){
        var values:[String:Any]=["operation":action,"id":row.id.uuidString.lowercased()]
        if action=="trigger"{values["event_id"]=UUID().uuidString.lowercased()}
        else{values["revision"]=row.revision}
        if action=="halt" { values["consent"]=true }
        pending=Command(label:action.capitalized+" · "+row.title,values:values)
    }

    private func send(_ values:[String:Any]){
        guard !busy else{return}
        busy=true;notice="";items=[]
        Task { @MainActor in
            defer{busy=false}
            do {
                let user=try await api.approvalIdentity()
                guard actor==nil || actor==user else{throw APIError.denied}
                actor=user
                let data=try await api.templateCommand(workspace,user,"schedules",values)
                let raw=try JSONSerialization.jsonObject(with:data)
                let action=values["operation"] as? String
                let rows:[[String:Any]]
                if action=="list",let list=raw as? [[String:Any]]{rows=list}
                else if action != "list",let row=raw as? [String:Any]{rows=[row]}
                else{throw APIError.invalidResponse}
                guard rows.count<=20 else{throw APIError.invalidResponse}
                var found:[Schedule]=[]
                for row in rows {
                    guard row["workspace_id"] as? String==workspace.uuidString.lowercased(),
                          row["actor_id"] as? String==user.uuidString.lowercased(),
                          let key=row["id"] as? String,let id=UUID(uuidString:key) else{throw APIError.invalidResponse}
                    if action=="trigger" {
                        guard row["kind"] as? String=="workflow_run",row["resource_id"] as? String==key else{throw APIError.invalidResponse}
                        notice="Workflow job "+key;return
                    }
                    guard action=="list" || key==values["id"] as? String,let name=row["title"] as? String,
                          let state=row["state"] as? String,let trigger=row["trigger_kind"] as? String,
                          let revision=row["revision"] as? Int,revision>0 else{throw APIError.invalidResponse}
                    found.append(Schedule(id:id,title:name,state:state,trigger:trigger,json:pretty(row),revision:revision))
                }
                items=found
                if action=="create"{draft=""}
                if found.isEmpty{notice="No schedules."}
            } catch { notice="Unconfirmed. Refresh schedules and jobs before retrying. "+(values["id"] as? String ?? "") }
        }
    }
}
