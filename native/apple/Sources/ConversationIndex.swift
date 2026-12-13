import SwiftUI

struct IndexEntry: Decodable, Identifiable {
    let id: UUID
    let workspace_id: UUID
    let actor_id: UUID
    let conversation_stamp: String
    let revision: Int
    let title: String?
    let preview: String
    let archived: Bool
    let pinned: Bool
    let turn_count: Int
    let objective: Bool
}

struct ConversationIndex: View {
    let api: NativeAPI
    let workspace: UUID
    let open: (UUID, Bool) -> Void
    @State private var query = ""
    @State private var archived = false
    @State private var rows: [IndexEntry] = []
    @State private var busy = false
    @State private var notice = ""
    @State private var selected: IndexEntry?
    @State private var title = ""
    @State private var pin = false
    @State private var archive = false
    @State private var group = false

    var body: some View {
        DisclosureGroup("Search and organize Gemini conversations") {
            TextField("Title, prompt or request ID",text:$query)
                .onChange(of:query) { _,_ in reset() }
            Toggle("Archived only",isOn:$archived)
                .onChange(of:archived) { _,_ in reset() }
            Button("Search retained turns") { Task { await search() } }.disabled(query.count > 100)
            if !notice.isEmpty { Text(notice).font(.caption) }
            if let row = selected {
                Text(row.preview).font(.footnote)
                TextField("Title",text:$title)
                Toggle("Pin",isOn:$pin)
                Toggle("Archive",isOn:$archive)
                if row.turn_count > 1 {
                    Toggle("Apply all changes to \(row.turn_count) retained turns including hidden results",isOn:$group)
                }
                Button("Save changes") { Task { await save(row) } }.disabled(title.count > 100)
                Button("Cancel editing") { selected = nil }
            } else {
                ForEach(rows) { row in
                    DisclosureGroup((row.pinned ? "★ " : "") + (row.title ?? row.preview)) {
                        Text(row.preview).font(.caption)
                        Button("Open conversation") { reset(); open(row.id,false) }
                        if row.objective { Button("Open objective") { reset(); open(row.id,true) } }
                        Button("Edit labels") {
                            title = row.title ?? ""; pin = row.pinned; archive = row.archived
                            group = false; selected = row
                        }
                    }
                }
            }
        }.disabled(busy)
    }

    private func reset() { rows = []; selected = nil; notice = "" }
    @MainActor private func search() async {
        guard !busy else { return }
        busy = true; reset()
        defer { busy = false }
        do {
            rows = try await api.searchIndex(workspace:workspace,query:query,archived:archived)
            notice = rows.isEmpty ? "No retained matches." : "\(rows.count) results · up to 100 turns"
        } catch { notice = "History unavailable." }
    }
    @MainActor private func save(_ row: IndexEntry) async {
        guard !busy else { return }
        busy = true
        defer { busy = false }
        do {
            try await api.updateIndex(workspace:workspace,row:row,title:title,pin:pin,archive:archive,group:group)
            reset(); notice = "Changes saved. Search again to view current labels."
        } catch { reset(); notice = "Changes unconfirmed. Search again before editing." }
    }
}
