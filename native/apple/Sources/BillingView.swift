import SwiftUI

private struct BillingLedger: Decodable {
    struct Offer: Decodable {
        let label:String
        let change:[String:String]
    }
    let workspace_id,actor_id:UUID
    let revision,members:Int
    let entitled,reporting,payments_enabled,can_edit:Bool
    let actions:[Offer]
}

struct BillingView:View {
    let api:NativeAPI
    let workspace:UUID
    @State private var ledger:BillingLedger?
    @State private var report=""
    @State private var choice:BillingLedger.Offer?
    @State private var label=""
    @State private var tax=""
    @State private var rate=""
    @State private var busy=false
    @State private var notice=""
    @State private var confirmed=false

    var body:some View {
        Form {
            WorkspaceEntitlements(api:api,workspace:workspace).id(workspace)
            Text("Only internal cost allocation. No payment is due. Prepare seat estimates under Statements.")
            Button("Refresh billing"){send(nil)}
            Text(notice)
            if let current=ledger {
                Text("Revision \(current.revision) · \(current.members) active members")
                Text(current.entitled ? "Internal invoicing enabled" : "Internal invoicing inactive")
                DisclosureGroup("Terms, invoice details and change history"){
                    Text(verbatim:report).textSelection(.enabled)
                    ShareLink(item:report){Text("Export internal records")}
                }
                if current.can_edit {
                    Menu("Choose a decision"){
                        ForEach(Array(current.actions.enumerated()),id:\.offset){ _,offer in
                            Button(offer.label){choice=offer;confirmed=false;label="";tax="";rate=""}
                        }
                    }
                    if let selected=choice {
                        Text(selected.label)
                        if selected.change["action"]=="subscribe" {
                            TextField("Tax label",text:$label)
                            TextField("Tax basis points",text:$tax)
                            TextField("Minor units per million verified tokens",text:$rate)
                        }
                        Toggle("Confirm these internal terms",isOn:$confirmed)
                        Button("Record decision"){send(selected)}.disabled(!confirmed)
                    }
                }
            }
        }.disabled(busy).navigationTitle("Internal billing")
            .onChange(of:tax){_,_ in confirmed=false}
            .onChange(of:label){_,_ in confirmed=false}
            .onChange(of:rate){_,_ in confirmed=false}
    }

    private func send(_ offer:BillingLedger.Offer?) {
        guard !busy else{return}
        busy=true
        let current=ledger
        Task { @MainActor in
            defer{busy=false;confirmed=false;choice=nil}
            do{
                let actor=try await api.approvalIdentity()
                var body:[String:Any]=[:]
                if let offer {
                    guard let current,current.actor_id==actor,confirmed else{throw APIError.denied}
                    var change:[String:Any]=offer.change
                    change["id"]=UUID().uuidString.lowercased()
                    change["revision"]=current.revision
                    change["consent"]=true
                    if offer.change["action"]=="subscribe" {
                        guard let bps=Int(tax),let unit=Int(rate) else{throw APIError.invalidResponse}
                        change["tax_label"]=label;change["tax_bps"]=bps;change["rate_minor"]=unit
                    }
                    body["change"]=change
                }
                let data=try await api.templateCommand(workspace,actor,"billing",body)
                let result=try JSONDecoder().decode(BillingLedger.self,from:data)
                guard result.actor_id==actor,result.workspace_id==workspace,!result.payments_enabled,
                      var record=try JSONSerialization.jsonObject(with:data) as? [String:Any] else{throw APIError.denied}
                record.removeValue(forKey:"actions")
                report=String(decoding:try JSONSerialization.data(withJSONObject:record,options:[.prettyPrinted,.sortedKeys]),as:UTF8.self)
                ledger=result;notice=offer==nil ? "Ledger loaded." : "Internal decision recorded."
            }catch{ledger=nil;report="";notice="Action unconfirmed. Refresh before trying again."}
        }
    }
}
