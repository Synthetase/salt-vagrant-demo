# -*- mode: ruby -*-
# vi: set ft=ruby :

# SaltStack Agentic AI Orchestrator - Vagrant Configuration
# ==========================================================
# 1 Salt Master (orchestrator) + 4 Salt Minions (AI agents)
#
# Agents:
#   minion1 - Research Agent  (search, summarize, extract)
#   minion2 - Action Agent    (execute, deploy, fix)
#   minion3 - Reviewer Agent  (review, validate, approve)
#   minion4 - Reporter Agent  (format, report, notify)

VAGRANTFILE_API_VERSION = "2"

Vagrant.configure(VAGRANTFILE_API_VERSION) do |config|
  os = "generic/ubuntu2004"
  net_ip = "192.168.56"

  config.vm.define :master, primary: true do |master_config|
    master_config.vm.provider "virtualbox" do |vb|
        vb.memory = "2048"
        vb.cpus = 2
        vb.name = "master"
    end

    master_config.vm.box = "#{os}"
    master_config.vm.host_name = 'saltmaster.local'
    master_config.vm.network "private_network", ip: "#{net_ip}.10"
    master_config.vm.network "forwarded_port", guest: 8000, host: 8000
    master_config.vm.synced_folder "saltstack/salt/", "/srv/salt"
    master_config.vm.synced_folder "saltstack/pillar/", "/srv/pillar"

    master_config.vm.provision :salt do |salt|
      salt.master_config = "saltstack/etc/master"
      salt.master_key = "saltstack/keys/master_minion.pem"
      salt.master_pub = "saltstack/keys/master_minion.pub"
      salt.minion_key = "saltstack/keys/master_minion.pem"
      salt.minion_pub = "saltstack/keys/master_minion.pub"
      salt.seed_master = {
                          "minion1" => "saltstack/keys/minion1.pub",
                          "minion2" => "saltstack/keys/minion2.pub",
                          "minion3" => "saltstack/keys/minion3.pub",
                          "minion4" => "saltstack/keys/minion4.pub"
                         }

      salt.install_type = "stable"
      salt.install_master = true
      salt.no_minion = true
      salt.verbose = true
      salt.colorize = true
      salt.bootstrap_options = "-P -c /tmp -x python3"
    end

    # Install salt-api and create API user
    master_config.vm.provision "shell", inline: <<-SHELL
      apt-get update -qq
      apt-get install -y -qq salt-api python3-cherrypy3 > /dev/null 2>&1
      useradd -m saltdev 2>/dev/null || true
      echo "saltdev:saltdev" | chpasswd
      systemctl restart salt-master
      systemctl enable salt-api
      systemctl restart salt-api
    SHELL
  end


  [
    ["minion1",    "#{net_ip}.11",    "1024",    os ],
    ["minion2",    "#{net_ip}.12",    "1024",    os ],
    ["minion3",    "#{net_ip}.13",    "1024",    os ],
    ["minion4",    "#{net_ip}.14",    "1024",    os ],
  ].each do |vmname,ip,mem,os|
    config.vm.define "#{vmname}" do |minion_config|
      minion_config.vm.provider "virtualbox" do |vb|
          vb.memory = "#{mem}"
          vb.cpus = 1
          vb.name = "#{vmname}"
      end

      minion_config.vm.box = "#{os}"
      minion_config.vm.hostname = "#{vmname}"
      minion_config.vm.network "private_network", ip: "#{ip}"

      minion_config.vm.provision :salt do |salt|
        salt.minion_config = "saltstack/etc/#{vmname}"
        salt.minion_key = "saltstack/keys/#{vmname}.pem"
        salt.minion_pub = "saltstack/keys/#{vmname}.pub"
        salt.install_type = "stable"
        salt.verbose = true
        salt.colorize = true
        salt.bootstrap_options = "-P -c /tmp -x python3"
      end

      # Create agent task directory for beacon file watching
      minion_config.vm.provision "shell", inline: <<-SHELL
        mkdir -p /srv/agent/tasks /srv/agent/results /srv/agent/logs
        chmod 755 /srv/agent/tasks /srv/agent/results /srv/agent/logs
      SHELL
    end
  end
end
