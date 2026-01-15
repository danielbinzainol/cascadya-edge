packer {
  required_plugins {
    qemu = {
      version = ">= 1.0.0"
      source  = "github.com/hashicorp/qemu"
    }
    ansible = {
      version = ">= 1.1.0"
      source  = "github.com/hashicorp/ansible"
    }
  }
}

variable "iso_url"      { type = string }
variable "iso_checksum" { type = string }
variable "ssh_username" { type = string }
variable "ssh_password" { type = string }
variable "ovmf_code"    { type = string }
variable "ovmf_vars"    { type = string }

source "qemu" "debian-uefi" {
  iso_url      = var.iso_url
  iso_checksum = var.iso_checksum

  output_directory = "output-debian-uefi"
  shutdown_command = "echo '${var.ssh_password}' | sudo -S shutdown -P now"
  disk_size        = "8G"
  format           = "raw"
  accelerator      = "kvm"
  headless         = false

  efi_boot          = true
  efi_firmware_code = var.ovmf_code
  efi_firmware_vars = var.ovmf_vars

  ssh_username = var.ssh_username
  ssh_password = var.ssh_password
  ssh_timeout  = "30m"

  memory = 2048
  cpus   = 2

  boot_wait = "5s"
  boot_command = [
    "c",
    "<wait>",
    "linux /install.amd/vmlinuz ",
    "auto=true ",
    "priority=critical ",
    "url=http://{{ .HTTPIP }}:{{ .HTTPPort }}/preseed-uefi.cfg ",
    "domain=local ",
    "hostname=cascadya ",
    "--- <enter>",
    "initrd /install.amd/initrd.gz<enter>",
    "boot<enter>"
  ]

  http_directory = "http"
}

build {
  sources = ["source.qemu.debian-uefi"]

  provisioner "ansible" {
    playbook_file = "ansible/site.yml"
    user          = var.ssh_username
    use_proxy     = false
    extra_arguments = [
      "--extra-vars",
      "ansible_password=${var.ssh_password} ansible_become_pass=${var.ssh_password} ansible_ssh_common_args='-o StrictHostKeyChecking=no'"
    ]
  }

provisioner "shell" {
  inline = [
    "sudo apt-get clean",
    "sudo rm -rf /var/lib/apt/lists/*",
    "sudo bash -c 'rm -f /root/.bash_history /home/*/.bash_history'"
  ]
}
}
