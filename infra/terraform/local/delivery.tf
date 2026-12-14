# Enabling a consumer never registers a destination or creates a database role.
variable "artifact_delivery" {
  description = "One approved artifact endpoint and a dedicated worker login. All secrets are file references."
  type = object({
    workspace = string
    hostname = string
    ipv4 = string
    dsn_file = string
    signing_key_file = string
  })
  default = null
  validation {
    condition = var.artifact_delivery==null ? true : (
      var.enable_approvals && var.local_model!=null &&
      can(regex("^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$",var.artifact_delivery.workspace)) &&
      can(regex("^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\\.)+[a-z]{2,63}$",var.artifact_delivery.hostname)) &&
      length(var.artifact_delivery.hostname)<=253 &&
      can(cidrnetmask("@{var.artifact_delivery.ipv4}/32")) &&
      var.artifact_delivery.signing_key_file!=var.artifact_delivery.dsn_file &&
      alltrue([for file in [var.artifact_delivery.signing_key_file,var.artifact_delivery.dsn_file]:
        can(regex("^/[^\\r\\n]+$",file)) && file==abspath(file) &&
        !contains(values(var.worker_secret_files),file) &&
        !contains([try(var.browser_tls.pem_file,""),try(var.browser_tls.config_file,""),
          try(var.orcid.client_secret_file,""),try(var.orcid.broker_dsn_file,""),
          try(var.local_model.token_file,""),var.metrics_token_file],file)
      ]))
    error_message = "Enable approvals and local studios. Supply a workspace, DNS hostname, pinned IPv4 and two dedicated absolute secret paths."
  }
}

locals {
  delivery_flags = {
    THINKFRAME_ARTIFACT_DELIVERY = tostring(var.artifact_delivery!=null)
  }
  delivery_service = var.artifact_delivery==null ? {} : {
    "artifact-delivery" = {
      network = "host"
      command = ["python","-m","artifact_dispatch"]
      env = merge(local.delivery_flags,{
        THINKFRAME_APPROVALS_ENABLED = tostring(var.enable_approvals)
        THINKFRAME_DELIVERY_WORKSPACE = var.artifact_delivery.workspace
        THINKFRAME_DELIVERY_HOST = var.artifact_delivery.hostname
        THINKFRAME_DELIVERY_IP = var.artifact_delivery.ipv4
        THINKFRAME_DELIVERY_KEY_FILE = "/run/secrets/delivery-key"
        THINKFRAME_DELIVERY_DSN_FILE = "/run/secrets/delivery-dsn"
      })
      mounts = [
        {source=var.artifact_delivery.signing_key_file,target="/run/secrets/delivery-key",ro=true},
        {source=var.artifact_delivery.dsn_file,target="/run/secrets/delivery-dsn",ro=true}
      ]
      memory = 192
    }
  }
}
