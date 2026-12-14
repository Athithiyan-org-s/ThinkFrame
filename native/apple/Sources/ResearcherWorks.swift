import SwiftUI

private struct ResearcherLink: Decodable {
    struct Work: Decodable {
        let title,doi:String
    }
    let workspace_id,actor_id:UUID
    let revision:Int
    let researcher:String?
    let works:[Work]?
}

struct ResearcherWorks: View {
    let api:NativeAPI
    let workspace:UUID
    @Binding var doi:String
    @State private var link:ResearcherLink?
    @State private var browser:URL?
    @State private var loading=false
    @State private var notice=""
    var body:some View {
        DisclosureGroup("Public works from ORCID"){
            if let browser {
                Link("Manage the workspace link in your browser",destination:browser)
                Text("Sign in to the same account and choose this workspace. Return here to refresh.").font(.caption)
            }
            Button("Refresh researcher identity"){ Task { await load(nil) } }
            if let link,let researcher=link.researcher {
                Text(researcher)
                Button("Request public DOIs from ORCID"){ Task { await load(link) } }
                let works=link.works ?? []
                ForEach(works.indices,id:\.self){index in
                    let work=works[index]
                    Text(work.title)
                    Button("Select "+work.doi){ doi=work.doi }
                }
            }
            Text(notice).font(.caption)
        }.disabled(loading)
        .task { browser=try? await api.integrationLink() }
    }

    @MainActor private func load(_ previous:ResearcherLink?) async {
        guard !loading else { return }
        loading=true; notice=""; link=nil
        defer { loading=false }
        do {
            let actor=try await api.approvalIdentity()
            var command:[String:Any]=["operation":"status"]
            if let previous {
                guard previous.actor_id==actor else{throw APIError.denied}
                command=["operation":"works","revision":previous.revision]
            }
            let result=try await api.templateCommand(workspace,actor,"orcid",command)
            let value=try JSONDecoder().decode(ResearcherLink.self,from:result)
            guard value.actor_id==actor,value.workspace_id==workspace,value.revision>=0,
                  (value.works != nil)==(previous != nil),
                  (value.works ?? []).count<=10,
                  (value.works ?? []).allSatisfy({$0.title.count<=240 && $0.doi.utf8.count<=173}),
                  try await api.approvalIdentity()==actor else{throw APIError.invalidResponse}
            if let previous {
                guard value.researcher==previous.researcher,value.revision==previous.revision else{throw APIError.denied}
            }
            link=value
            if value.researcher==nil { notice="No linked researcher." }
            else if value.works?.isEmpty==true { notice="No supported public DOI records returned." }
        }catch{notice="Could not load researcher information. Refresh the link."}
    }
}
