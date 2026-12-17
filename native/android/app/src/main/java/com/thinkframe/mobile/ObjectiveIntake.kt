package com.thinkframe.mobile

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.util.UUID

private fun JSONArray?.objects(): List<JSONObject> =
    if (this == null) emptyList() else (0 until length()).map { getJSONObject(it) }

private fun label(value: String) = value.replace('_', ' ')

@Composable
fun ObjectiveIntake(api: NativeApi, workspace: String) {
    val scope = rememberCoroutineScope()
    var expanded by remember(api, workspace) { mutableStateOf(false) }
    var instructions by remember(api, workspace) { mutableStateOf("") }
    var missing by remember(api, workspace) { mutableStateOf("") }
    var id by remember(api, workspace) { mutableStateOf("") }
    var intake by remember(api, workspace) { mutableStateOf<JSONObject?>(null) }
    var history by remember(api, workspace) { mutableStateOf<JSONObject?>(null) }
    val answers = remember(api, workspace) { mutableStateMapOf<String, String>() }
    var pending by remember(api, workspace) { mutableStateOf(false) }
    var notice by remember(api, workspace) { mutableStateOf("") }
    var confirmation by remember(api, workspace) { mutableStateOf<Pair<String, JSONObject?>?>(null) }
    val owner = remember(api, workspace) { Any() }
    val currentOwner by rememberUpdatedState(owner)

    fun send(operation: String, values: JSONObject = JSONObject()) {
        val target = runCatching { UUID.fromString(id).toString() }.getOrNull() ?: return
        if (pending || id.lowercase() != target) return
        pending = true
        notice = if (operation == "propose") "Assessing deliverables and routes…" else "Reading objective state…"
        scope.launch {
            try {
                val actor = api.approvalIdentity()
                suspend fun request(kind: String, body: JSONObject = JSONObject()): JSONObject {
                    body.put("id", target).put("operation", kind)
                    return JSONObject(api.templateCommand(workspace, actor, "objectives", body)).also {
                        require(it.getString("id") == target && it.getString("workspace_id") == workspace &&
                            it.getString("actor_id") == actor && !it.getBoolean("execution_authorized"))
                    }
                }
                val result = request(operation, values)
                val proposed = if (result.has("proposals")) result else request("plans")
                val retained = if (result.has("proposals")) request("read") else result
                require(api.approvalIdentity() == actor)
                currentCoroutineContext().ensureActive()
                if (currentOwner !== owner) return@launch
                intake = retained
                history = proposed
                answers.clear()
                notice = ""
            } catch (error: CancellationException) {
                throw error
            } catch (_: Exception) {
                if (currentOwner === owner) {
                    intake = null
                    history = null
                    answers.clear()
                    notice = "Objective state unconfirmed. Read the saved ID and history before another action."
                }
            } finally {
                if (currentOwner === owner) pending = false
            }
        }
    }

    Button({ expanded = !expanded }, enabled = !pending) {
        Text(if (expanded) "Hide objective planning" else "Plan an objective")
    }
    if (!expanded) return
    Column {
        OutlinedTextField(instructions, { if (it.length <= 2400) instructions = it },
            label = { Text("Objective instructions") }, enabled = !pending)
        OutlinedTextField(missing, { if (it.length <= 400) missing = it },
            label = { Text("Missing information to request, if known") }, enabled = !pending)
        Button({
            id = UUID.randomUUID().toString()
            val required = JSONArray()
            if (missing.isNotBlank()) required.put(JSONObject().put("id", "details").put("question", missing))
            send("submit", JSONObject().put("intake", JSONObject()
                .put("instructions", instructions).put("surface", "chat").put("missing_inputs", required)))
        }, enabled = !pending && id.isBlank() && instructions.isNotBlank()) { Text("Save objective") }
        OutlinedTextField(id, {
            id = it.trim().take(36).lowercase()
            intake = null
            history = null
            answers.clear()
        }, label = { Text("Saved objective ID") }, enabled = !pending)
        Button({ send("read") }, enabled = !pending && id.length == 36) { Text("Read objective and history") }
        if (notice.isNotEmpty()) Text(notice)
        val retained = intake
        if (retained != null && retained.optString("id") == id) {
            val state = retained.getString("state")
            val version = retained.getInt("version")
            Text(label(state) + " · revision " + version)
            val contract = retained.optJSONObject("intake")
            contract?.optString("instructions")?.let { SelectionContainer { Text(it) } }
            for (item in contract?.optJSONArray("missing_inputs").objects()) {
                val question = item.getString("question")
                val key = item.getString("id")
                val previous = retained.optJSONObject("answers")?.optString(key).orEmpty()
                if (previous.isNotEmpty()) Text("$question · $previous")
                else if (state == "clarification_required") {
                    OutlinedTextField(answers[key].orEmpty(), { if (it.length <= 400) answers[key] = it },
                        label = { Text(question) }, enabled = !pending)
                    Button({
                        send("clarify", JSONObject().put("request_id", UUID.randomUUID().toString())
                            .put("version", version).put("answers", JSONObject().put(key, answers[key])))
                    }, enabled = !pending && !answers[key].isNullOrBlank()) { Text("Save clarification") }
                }
            }
            if (state == "ready_for_planning")
                Button({ send("propose", JSONObject().put("version", version)
                    .put("proposal_id", UUID.randomUUID().toString())) }, enabled = !pending) { Text("Propose plan") }
            if (state in setOf("ready_for_planning", "clarification_required"))
                Button({ confirmation = "cancel" to null }, enabled = !pending) { Text("Cancel objective") }

            for (proposal in history?.optJSONArray("proposals").objects()) {
                Text("Plan " + proposal.getInt("revision") + " · " + label(proposal.getString("state")))
                val plan = proposal.optJSONObject("plan")
                if (plan != null) {
                    Text(label(plan.getString("strategy")))
                    for (requirement in plan.optJSONArray("requirements").objects())
                        Text(requirement.getString("outcome") + " · " + requirement.getString("completion"))
                    for (task in plan.optJSONArray("tasks").objects())
                        Text(task.getString("id") + " · deliverables " + task.getJSONArray("deliverables") +
                            " · dependencies " + task.getJSONArray("after"))
                    for (route in plan.optJSONArray("routes").objects())
                        Text(route.getString("model") + " · " + route.getString("reason") + " · measured input " +
                            route.optString("input_tokens", "unavailable") + " · output ceiling " + route.getInt("output_ceiling"))
                    val capabilities = plan.optJSONObject("capabilities")
                    if (capabilities != null) Text("Local text " + label(capabilities.getString("local_text")) +
                        " · Gemini " + label(capabilities.getString("gemini")))
                    val blockers = plan.getJSONArray("blockers")
                    for (index in 0 until blockers.length()) Text(label(blockers.getString(index)))
                }
                if (proposal.getString("state") == "awaiting_review" && state == "ready_for_planning") {
                    Button({ confirmation = "accept" to proposal }, enabled = !pending) { Text("Accept plan") }
                    Button({ confirmation = "reject" to proposal }, enabled = !pending) { Text("Reject plan") }
                }
            }
        }
    }
    confirmation?.let { (operation, proposal) ->
        AlertDialog(onDismissRequest = { confirmation = null },
            title = { Text("Confirm objective action") },
            text = { Text(if (operation == "accept") "Execution requires separate authorization." else "This updates your saved objective or proposal.") },
            confirmButton = { Button({
                confirmation = null
                if (proposal == null) send(operation)
                else send(operation, JSONObject().put("proposal_id", proposal.getString("id"))
                    .put("version", proposal.getInt("intake_version")).put("digest", proposal.getString("digest"))
                    .put("confirmed", true))
            }) { Text("Confirm") } },
            dismissButton = { Button({ confirmation = null }) { Text("Back") } })
    }
}
