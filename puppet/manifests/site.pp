# ==============================================================================
# Puppet Manifest: site.pp
# Target: Puppet Agent / Production Node (puppetagent.capacityconnect.internal)
# Course: INT333 DevOps Advance Configuration Management
# Student / Author: Tushar Thakur (Registration No: 12321168)
#
# Declarative State Enforcement:
# 1. Package Management: apt-get update, python3, python3-pip, python3-venv, git, nginx
# 2. Application Deployment: /var/www/capacity_connect environment & repo setup
# 3. WSGI Daemon: Systemd Gunicorn unit service configuration & management
# 4. Reverse Proxy: Nginx virtual host proxying Port 80 -> Gunicorn Port 8000
# ==============================================================================

node default {

  # Stage 1: OS Package Repository Synchronization
  exec { 'apt_update':
    command => '/usr/bin/apt-get update -y',
    path    => ['/usr/bin', '/bin'],
    timeout => 300,
  }

  # Stage 2: Declarative Package Installations
  package { ['python3', 'python3-pip', 'python3-venv', 'git', 'nginx']:
    ensure  => installed,
    require => Exec['apt_update'],
  }

  # Stage 3: Application Directory Management
  file { '/var/www/capacity_connect':
    ensure  => directory,
    owner   => 'www-data',
    group   => 'www-data',
    mode    => '0755',
    require => Package['nginx'],
  }

  # Stage 4: Application Code Deployment & Virtual Environment Setup
  exec { 'deploy_capacity_connect':
    command => '/bin/bash -c "
      set -e
      if [ ! -f /var/www/capacity_connect/manage.py ]; then
        rm -rf /var/www/capacity_connect/* /var/www/capacity_connect/.[!.]* || true
        git clone https://github.com/Tushar1813/Capacity-Connect-Application.git /var/www/capacity_connect
      fi
      if [ ! -d /var/www/capacity_connect/venv ]; then
        python3 -m venv /var/www/capacity_connect/venv
      fi
      /var/www/capacity_connect/venv/bin/pip install --upgrade pip
      /var/www/capacity_connect/venv/bin/pip install -r /var/www/capacity_connect/requirements.txt
      /var/www/capacity_connect/venv/bin/python /var/www/capacity_connect/manage.py migrate --noinput
      /var/www/capacity_connect/venv/bin/python /var/www/capacity_connect/manage.py collectstatic --noinput || true
      if [ -f /var/www/capacity_connect/seed_data.py ]; then
        /var/www/capacity_connect/venv/bin/python /var/www/capacity_connect/seed_data.py || true
      fi
      chown -R www-data:www-data /var/www/capacity_connect
    "',
    path    => ['/usr/bin', '/usr/local/bin', '/bin'],
    creates => '/var/www/capacity_connect/manage.py',
    timeout => 600,
    require => [Package['python3-venv'], Package['git'], File['/var/www/capacity_connect']],
  }

  # Stage 5: Gunicorn Systemd Service Unit File
  file { '/etc/systemd/system/capacity_connect.service':
    ensure  => file,
    owner   => 'root',
    group   => 'root',
    mode    => '0644',
    content => "[Unit]
Description=Gunicorn WSGI daemon for Capacity Connect LMS Portal
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/capacity_connect
ExecStart=/var/www/capacity_connect/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 capacity_connect.wsgi:application
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
",
    notify  => Exec['systemd_daemon_reload'],
    require => Exec['deploy_capacity_connect'],
  }

  # Reload systemd when unit definition changes
  exec { 'systemd_daemon_reload':
    command     => '/bin/systemctl daemon-reload',
    refreshonly => true,
  }

  # Ensure Gunicorn service is actively running and enabled at boot
  service { 'capacity_connect':
    ensure    => running,
    enable    => true,
    require   => [File['/etc/systemd/system/capacity_connect.service'], Exec['systemd_daemon_reload']],
    subscribe => File['/etc/systemd/system/capacity_connect.service'],
  }

  # Stage 6: Nginx Reverse Proxy Configuration (Port 80 -> Port 8000)
  file { '/etc/nginx/sites-available/capacity_connect':
    ensure  => file,
    owner   => 'root',
    group   => 'root',
    mode    => '0644',
    content => "server {
    listen 80;
    server_name _;

    client_max_body_size 50M;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        alias /var/www/capacity_connect/staticfiles/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_connect_timeout 60s;
        proxy_read_timeout 60s;
    }
}
",
    require => Package['nginx'],
  }

  # Enable the site via symlink
  file { '/etc/nginx/sites-enabled/capacity_connect':
    ensure  => link,
    target  => '/etc/nginx/sites-available/capacity_connect',
    require => File['/etc/nginx/sites-available/capacity_connect'],
    notify  => Service['nginx'],
  }

  # Remove default Nginx welcome page
  file { '/etc/nginx/sites-enabled/default':
    ensure => absent,
    notify => Service['nginx'],
  }

  # Ensure Nginx service is running and enabled at boot
  service { 'nginx':
    ensure    => running,
    enable    => true,
    require   => Package['nginx'],
    subscribe => File['/etc/nginx/sites-available/capacity_connect'],
  }

}
