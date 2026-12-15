locals {
  speech_flags = var.speech == null ? { THINKFRAME_MEDIA_STORAGE_ENABLED=tostring(var.media_storage) } : {
    THINKFRAME_MEDIA_STORAGE_ENABLED = "true"
    THINKFRAME_LOCAL_SPEECH          = "true"
    THINKFRAME_SPEECH_WORKSPACE      = var.speech.workspace
    THINKFRAME_SPEECH_DIGEST         = var.speech.sha256
  }
  speech_services = var.speech == null ? {} : {
    "speech-worker" = {
      network = "host"
      command = ["python", "-m", "speech_worker"]
      env = merge(local.worker_base, local.speech_flags, local.metrics_env, {
        THINKFRAME_LOCAL_WORKER_SUPABASE_URL          = var.supabase_origin
        THINKFRAME_LOCAL_WORKER_SERVICE_ROLE_KEY_FILE = "/run/secrets/worker-role"
        THINKFRAME_WORKER_METRICS_ENABLED             = tostring(var.metrics_token_file != "")
      })
      mounts = concat(local.redis_mount, local.metrics_mount, [
        { source = var.speech.socket_dir, target = "/run/thinkframe/speech", ro = true },
        { source = var.worker_secret_files["speech-worker"], target = "/run/secrets/worker-role", ro = true }
      ])
      memory = 256
    }
    "speech-recognizer" = {
      network = "none"
      command = []
      env = {
        THINKFRAME_SPEECH_DIGEST = var.speech.sha256
        THINKFRAME_SPEECH_WORKSPACE = var.speech.workspace
        THINKFRAME_SPEECH_CPU_MEMORY_MIB = "4096"
      }
      mounts = [
        { source = var.speech.socket_dir, target = "/run/thinkframe/speech", ro = false },
        { source = var.speech.directory, target = "/models/approved", ro = true },
        { source = var.speech.manifest, target = "/models/manifest.json", ro = true }
      ]
      memory = 4096
    }
  }
  browser_service = var.enable_browser ? {
    browser = {
      network = "host"
      command = []
      env = merge(local.read_flags, local.local_flags, local.write_flags, local.speech_flags, local.training_flags, {
        HOSTNAME                      = "127.0.0.1"
        PORT                          = "3010"
        PYTHON_CORE_URL               = "http://127.0.0.1:8000"
        NEXT_PUBLIC_APP_URL           = local.browser_url
        THINKFRAME_ORCID_ENABLED       = tostring(var.orcid!=null)
        NEXT_PUBLIC_SUPABASE_URL      = var.supabase_origin
        NEXT_PUBLIC_SUPABASE_ANON_KEY = var.supabase_public_key
      })
      mounts = []
      memory = 768
    }
  } : {}
}

output "browser_origin" {
  value = var.enable_browser ? local.browser_url : null
}
