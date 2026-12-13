import SwiftUI

private struct BoardPage: Decodable {
    struct Project: Decodable, Identifiable {
        let id, owner_id: UUID
        let name: String
        let revision: Int
    }
    struct Work: Decodable, Identifiable {
        let id, assigned: UUID
        let title, state: String
        let due: String?
    }
    struct Shared: Decodable {
        struct Content: Decodable { let text, studio: String }
        let id, workspace_id, actor_id: UUID
        let kind, title: String
        let revision: Int
        let content: Content
        var key: String { actor_id.uuidString + id.uuidString + String(revision) }
    }
    let actor_id, workspace_id: UUID
    let boards: [Project]
    let members: [UUID]?
    let tasks: [Work]?
    let artifacts: [Shared]?

    func validate(_ workspace: UUID, _ actor: UUID, _ id: UUID?) throws {
        guard workspace_id == workspace, actor_id == actor, boards.count <= 100,
              Set(boards.map(\.id)).count == boards.count else { throw APIError.invalidResponse }
        if let id {
            guard boards.count == 1, let row = boards.first, row.id == id,
                  let members, members.count <= 25, members.contains(actor), members.contains(row.owner_id),
                  let tasks, tasks.count <= 100, tasks.allSatisfy({members.contains($0.assigned)}),
                  let artifacts, artifacts.count <= 20, artifacts.allSatisfy({
                      $0.kind == "artifact" && $0.workspace_id == workspace && members.contains($0.actor_id)
                  }) else { throw APIError.invalidResponse }
        }
    }
}

struct Boards: View {
    let api: NativeAPI
    let workspace: UUID
    @State private var page: BoardPage?
    @State private var busy = false
    @State private var notice = ""
    @State private var title = ""
    @State private var assignee: UUID?

    var body: some View {
        Form {
            Button("All projects") { Task { await load() } }
            if busy { ProgressView() }
            if !notice.isEmpty { Text(notice) }
            if let page {
                if let members = page.members, let project = page.boards.first {
                    Section(project.name) {
                        Button("Refresh") { Task { await load(project.id) } }
                        TextField("New task",text:$title)
                        Picker("Assigned to",selection:$assignee) {
                            ForEach(members,id:\.self) { id in
                                Text(id == page.actor_id ? "Me" : id.uuidString).tag(Optional(id))
                            }
                        }
                        Button("Add task") {
                            if let assignee {
                                change(project, "task", ["title":title,"person":assignee.uuidString.lowercased()])
                            }
                        }.disabled(title.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty || title.count > 200)
                    }
                    Section("Tasks") {
                        ForEach(page.tasks ?? []) { work in
                            VStack(alignment:.leading) {
                                Text(work.title).bold()
                                Text(work.state + " · " + (work.assigned == page.actor_id ? "Me" : work.assigned.uuidString))
                                if let date = work.due { Text("Due " + date) }
                                if work.assigned == page.actor_id || page.actor_id == project.owner_id {
                                    Menu("Move task") {
                                        ForEach(["planned","active","done"].filter { $0 != work.state },id:\.self) { state in
                                            Button(state) {
                                                change(project,"move",["item":work.id.uuidString.lowercased(),"state":state])
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    Section("Shared versions") {
                        ForEach(page.artifacts ?? [],id:\.key) { artifact in
                            DisclosureGroup(artifact.title + " · v" + String(artifact.revision)) {
                                Text(artifact.content.studio + " · " + artifact.actor_id.uuidString)
                                Text(verbatim:artifact.content.text).textSelection(.enabled)
                            }
                        }
                    }
                } else {
                    ForEach(page.boards) { project in
                        Button(project.name) { Task { await load(project.id) } }
                    }
                }
            }
        }.navigationTitle("Projects").disabled(busy).task { await load() }
    }

    private func change(_ project: BoardPage.Project, _ action:String, _ fields:[String:Any]) {
        var command = fields
        command["revision"] = project.revision
        Task { await load(project.id, action, command) }
    }

    @MainActor private func load(_ board: UUID? = nil, _ action: String = "read", _ fields:[String:Any] = [:]) async {
        guard !busy else { return }
        busy = true; notice = ""
        let identity = page?.actor_id
        page = nil
        defer { busy = false }
        do {
            var command = fields
            command["operation"] = "board"
            command["action"] = board == nil ? "list" : action
            command["board"] = board?.uuidString.lowercased()
            let actor: UUID
            if let identity { actor = identity } else { actor = try await api.approvalIdentity() }
            let data = try await api.artifactRequest(workspace:workspace,actor:actor,values:command)
            let result = try JSONDecoder().decode(BoardPage.self,from:data)
            try result.validate(workspace,actor,board)
            title = ""; assignee = actor; page = result
            if result.boards.isEmpty { notice = "No shared projects." }
        } catch { notice = "Project unavailable or change unconfirmed. Reload all projects." }
    }
}
