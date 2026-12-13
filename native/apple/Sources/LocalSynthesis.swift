import SwiftUI

struct EvidencePreview: Decodable {
    let id, actor_id, workspace_id: UUID
    let prompt, digest: String
}

struct LocalSynthesis: View {
    let api: NativeAPI
    let workspace: UUID
    let rows: [GeminiRun]
    @State private var goal = "Compare these answers and explain differences. Cite the source IDs."
    @State private var preview: EvidencePreview?
    @State private var notice = ""
    @State private var busy = false
    @State private var saved = false

    var body: some View {
        DisclosureGroup("Synthesize on the local model") {
            Text("Use the workspace server’s local model. Approved excerpts will remain in local history even if the original is removed.")
            TextField("Local objective",text:$goal,axis:.vertical)
                .onChange(of:goal){ _,_ in preview=nil;notice="";saved=false }
            if let preview {
                Text(verbatim:preview.prompt).textSelection(.enabled)
                Button("Authorize this copy and queue local analysis") { Task { await submit() } }.disabled(saved)
            } else {
                Button("Preview exact excerpts") { Task { await submit() } }
                    .disabled(goal.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty || goal.utf8.count>400)
            }
            if !notice.isEmpty { Text(notice).font(.footnote) }
        }.disabled(busy)
    }

    @MainActor private func submit() async {
        guard !busy, !saved, let first=rows.first else { return }
        busy=true;notice=""
        defer {busy=false}
        do {
            let id=preview?.id ?? UUID()
            let data=try await api.transferEvidence(workspace:workspace,rows:rows,goal:goal,id:id,preview:preview)
            if let preview {
                let job=try JSONDecoder().decode(LocalRun.self,from:data)
                try job.validate(workspace:workspace)
                guard job.id==id, job.mode=="team", job.actor_id==first.actor_id,
                      job.prompt.utf8.elementsEqual(preview.prompt.utf8) else { throw APIError.invalidResponse }
                saved=true;notice="Saved in local team runs · " + id.uuidString
            } else {
                let copy=try JSONDecoder().decode(EvidencePreview.self,from:data)
                struct Payload: Decodable {
                    struct Source:Decodable { let id:UUID; let model,excerpt:String }
                    let objective:String
                    let sources:[Source]
                }
                let info=try JSONDecoder().decode(Payload.self,from:Data(copy.prompt.utf8))
                guard copy.id==id,copy.actor_id==first.actor_id,copy.workspace_id==workspace,
                      copy.digest.range(of:"^[0-9a-f]{64}$",options:.regularExpression) != nil,
                      info.objective.utf8.elementsEqual(goal.utf8),info.sources.count==rows.count,
                      zip(info.sources,rows).allSatisfy({ item,row in
                        item.id==row.id && item.model==row.model_id && !item.excerpt.isEmpty &&
                        (row.answer ?? "").utf8.starts(with:item.excerpt.utf8)
                      }) else {throw APIError.invalidResponse}
                preview=copy
            }
        } catch {notice="Unavailable or unconfirmed. Check local history before retrying the same request."}
    }
}
