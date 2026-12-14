import SwiftUI

private struct InstallOffer:Identifiable {
    let id=UUID()
    let title,detail:String
    let command:[String:Any]
}

struct Installations:View {
    let api:NativeAPI
    let workspace:UUID
    let kind:String
    @State private var actor:UUID?
    @State private var search=""
    @State private var mode="catalog"
    @State private var offset=0
    @State private var offers:[InstallOffer]=[]
    @State private var preview=""
    @State private var history=""
    @State private var selected:InstallOffer?
    @State private var more=false
    @State private var busy=false
    @State private var notice=""

    var body:some View {
        Form {
            Text("Copies have no credentials or grants. Review the full template. Uninstall removes unchanged copies. Detach preserves all local versions.")
            TextField("Title, project or copy ID",text:$search).onChange(of:search){_,_ in clear()}
            Picker("Show",selection:$mode) {
                Text("Published").tag("catalog")
                Text("Installed").tag("installed")
            }.onChange(of:mode){_,_ in clear()}
            Button("Search"){send(0)}
            Text(notice)
            if !preview.isEmpty {
                DisclosureGroup("Full results and permission requirements"){Text(verbatim:preview).textSelection(.enabled)}
            }
            ForEach(offers){ offer in
                DisclosureGroup(offer.title){
                    Text(verbatim:offer.detail).textSelection(.enabled)
                    Button(offer.title){selected=offer}
                }
            }
            if offset>0 {Button("Previous"){send(offset-10)}}
            if more {Button("Next"){send(offset+10)}}
            if !history.isEmpty {DisclosureGroup("Installation history"){Text(verbatim:history).textSelection(.enabled)}}
        }.disabled(busy).navigationTitle("Template manager")
        .alert(item:$selected){ item in
            Alert(title:Text(item.title),message:Text("Apply this exact version to your private library?"),
                  primaryButton:.default(Text("Confirm")){send(offset,item)},secondaryButton:.cancel())
        }
    }

    private func clear(){
        offers=[];preview="";history="";more=false;offset=0;selected=nil
    }

    private func send(_ start:Int,_ choice:InstallOffer?=nil){
        guard !busy else{return}
        busy=true
        Task { @MainActor in
            defer{busy=false}
            do{
                let user=try await api.approvalIdentity()
                guard actor==nil || actor==user else{throw APIError.denied}
                actor=user
                var body:[String:Any]=["operation":"installations","kind":kind,"query":search,"offset":start,"action":mode]
                if let choice {
                    var change=choice.command
                    change["consent"]=true
                    change["id"]=choice.id.uuidString.lowercased()
                    if change["copy_id"]==nil {change["copy_id"]=UUID().uuidString.lowercased()}
                    body["change"]=change
                }
                let data=try await api.templateCommand(workspace,user,"library",body)
                guard let result=try JSONSerialization.jsonObject(with:data) as? [String:Any],
                      result["actor_id"] as? String==user.uuidString.lowercased(),
                      result["workspace_id"] as? String==workspace.uuidString.lowercased(),
                      result["kind"] as? String==kind,let entries=result["entries"] as? [[String:Any]],
                      entries.count<=10,let events=result["history"] as? [[String:Any]] else{throw APIError.invalidResponse}
                func display(_ object:Any)throws->String{
                    String(decoding:try JSONSerialization.data(withJSONObject:object,options:[.prettyPrinted,.sortedKeys]),as:UTF8.self)
                }
                var list:[InstallOffer]=[]
                for entry in entries {
                    guard entry["grants_inherited"] as? Bool==false,let commands=entry["actions"] as? [[String:Any]] else{throw APIError.invalidResponse}
                    let publication=entry["publication"] as? [String:Any]
                    let copy=entry["installation"] as? [String:Any]
                    let name=(publication?["title"] as? String) ?? (copy?["copy_id"] as? String) ?? "Template"
                    for command in commands {
                        guard let op=command["operation"] as? String,let version=command["source_revision"] as? Int else{throw APIError.invalidResponse}
                        list.append(InstallOffer(title:"\(op) · \(name) v\(version)",detail:try display(entry),command:command))
                    }
                }
                offset=start;more=entries.count==10 && start<30000;offers=list
                preview=try display(entries);history=try display(events)
                notice=choice==nil ? "\(entries.count) results." : "Saved. Refresh My saved versions."
            }catch{clear();notice="Publication unavailable or changed. Refresh installations."}
        }
    }
}
