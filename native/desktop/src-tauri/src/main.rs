#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use tauri::{AppHandle, Manager, WebviewUrl, WebviewWindow, WebviewWindowBuilder};
use tauri::webview::NewWindowResponse;
use url::Url;
mod preferences;
mod session;
#[cfg(feature = "signed-updates")]
mod updates;

fn configured_origin() -> Result<Url, String> {
    let value = std::env::var("THINKFRAME_DESKTOP_WEB_ORIGIN")
        .map_err(|_| "Workspace origin not configured")?;
    let url = Url::parse(&value).map_err(|_| "Invalid workspace origin")?;
    let local = url.scheme() == "http" && url.host_str() == Some("127.0.0.1") &&
        url.port().is_some() && std::env::var("THINKFRAME_DESKTOP_LOCAL_PREVIEW").as_deref() == Ok("true");
    if (!local && url.scheme() != "https") || url.host_str().is_none() ||
        !url.username().is_empty() || url.password().is_some() ||
        url.path() != "/" || url.query().is_some() || url.fragment().is_some() {
        return Err("Only an approved HTTPS or explicit loopback origin is allowed".into());
    }
    Ok(url)
}

fn local_launcher(window: &WebviewWindow) -> Result<(), String> {
    if window.label() != "launcher" {
        return Err("Native bridge is restricted to the launcher".into());
    }
    Ok(())
}

#[tauri::command]
fn workspace_origin(window: WebviewWindow) -> Result<String, String> {
    local_launcher(&window)?;
    Ok(configured_origin()?.origin().ascii_serialization())
}

#[tauri::command]
async fn open_workspace(window: WebviewWindow, app: AppHandle, surface: Option<String>) -> Result<(), String> {
    local_launcher(&window)?;
    #[cfg(feature = "signed-updates")]
    let update_state = app.state::<updates::UpdateState>();
    #[cfg(feature = "signed-updates")]
    let _update_guard = updates::admission(&update_state)?;
    let mut url = configured_origin()?;
    let path = match surface.as_deref() {
        None | Some("home") => "/",
        Some("local") => "/app/local-ai",
        Some("agents") => "/app/agents",
        Some("approvals") => "/app/approvals",
        Some("chat") => "/app/chat",
        Some("compare") => "/app/compare",
        Some("knowledge") => "/app/knowledge",
        Some("workflows") => "/app/workflows",
        Some("media") => "/app/media",
        Some("research") => "/app/research",
        Some("coding") => "/app/coding",
        Some("documents") => "/app/documents",
        Some("data") => "/app/data",
        Some("creative") => "/app/creative",
        Some("integrations") => "/app/integrations",
        Some("activity") => "/app/activity",
        Some("models") => "/app/models",
        Some("team") => "/app/team",
        Some("agent-teams") => "/app/agent-teams",
        Some("workspaces") => "/app/workspaces",
        Some("ai-settings") => "/app/ai-settings",
        Some("profile") => "/app/profile",
        Some("account-settings") => "/app/account-settings",
        Some("settings") => "/app/settings",
        _ => return Err("Unsupported workspace surface".into()),
    };
    url.set_path(path);
    if let Some(existing) = app.get_webview_window("workspace") {
        if path != "/" {
            existing.navigate(url).map_err(|_| "Workspace unavailable")?;
        }
        existing.set_focus().map_err(|_| "Workspace unavailable")?;
        return Ok(());
    }
    let allowed = url.origin();
    WebviewWindowBuilder::new(&app, "workspace", WebviewUrl::External(url))
        .title("ThinkFrame Workspace")
        .inner_size(1200.0, 820.0)
        .on_navigation(move |destination| destination.origin() == allowed)
        .on_new_window(|_, _| NewWindowResponse::Deny)
        .build().map_err(|_| "Workspace unavailable")?;
    Ok(())
}

#[cfg(not(feature = "signed-updates"))]
#[tauri::command]
fn updates_configured(window: WebviewWindow) -> Result<bool,String> {
    local_launcher(&window)?;
    Ok(false)
}

#[tauri::command]
async fn clear_workspace_data(window: WebviewWindow, app: AppHandle, confirmed: bool) -> Result<(), String> {
    local_launcher(&window)?;
    if !confirmed { return Err("Confirmation required".into()); }
    #[cfg(feature = "signed-updates")]
    let update_state = app.state::<updates::UpdateState>();
    #[cfg(feature = "signed-updates")]
    let _update_guard = updates::admission(&update_state)?;
    let workspace = app.get_webview_window("workspace").ok_or("Open the workspace first")?;
    workspace.hide().map_err(|_| "Unable to hide workspace")?;
    if workspace.clear_all_browsing_data().is_err() {
        let _ = workspace.show();
        return Err("Unable to clear browser data".into());
    }
    workspace.destroy().map_err(|_| "Unable to close the workspace")?;
    Ok(())
}

fn main() {
    let builder = tauri::Builder::default().manage(session::DesktopSession::default()).manage(preferences::PreferencesLock::default());
    #[cfg(feature = "signed-updates")]
    let builder = builder
        .plugin(tauri_plugin_updater::Builder::new().build())
        .manage(updates::UpdateState::default())
        .invoke_handler(tauri::generate_handler![
        session::desktop_auth,session::desktop_request,session::desktop_notify,session::desktop_stream,
            workspace_origin, open_workspace, clear_workspace_data,
            preferences::read_preferences,preferences::save_preferences,preferences::clear_preferences,
            updates::updates_configured,updates::check_release,updates::install_release
        ]);
    #[cfg(not(feature = "signed-updates"))]
    let builder = builder.invoke_handler(tauri::generate_handler![
        session::desktop_auth,session::desktop_request,session::desktop_notify,session::desktop_stream,
        workspace_origin,open_workspace,clear_workspace_data,preferences::read_preferences,
        preferences::save_preferences,preferences::clear_preferences,updates_configured
    ]);
    builder.run(tauri::generate_context!()).expect("ThinkFrame desktop runtime unavailable");
}
