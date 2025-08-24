# Simple VPS Deploy (Ubuntu 22.04)

```bash
# Update & install deps
sudo apt update && sudo apt install -y docker.io docker-compose nginx

# Run the API container
sudo docker build -t kotakneo-opening-range /path/to/repo
sudo docker run -d --name kotak_api --restart=always -p 8000:8000   -e KOTAK_CONSUMER_KEY=your_key   -e KOTAK_ACCESS_TOKEN=your_token   -e KOTAK_USER_ID=your_id   -e PAPER=true   -e CORS_ORIGINS=*   kotakneo-opening-range

# Serve the frontend
sudo mkdir -p /var/www/kotak-frontend
sudo cp -r frontend/* /var/www/kotak-frontend/
sudo tee /etc/nginx/sites-available/kotak <<'CONF'
server {
  listen 80;
  server_name your-domain.com;

  root /var/www/kotak-frontend;
  index index.html;

  location /api/ {
    proxy_pass http://127.0.0.1:8000/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
  location / {
    try_files $uri $uri/ /index.html;
  }
}
CONF

sudo ln -s /etc/nginx/sites-available/kotak /etc/nginx/sites-enabled/kotak
sudo nginx -t && sudo systemctl reload nginx
```

Now visit `http://your-domain.com` for the UI. The UI expects the API at `http://your-domain.com/api`. If you use a different path, set `localStorage.base` in the browser console to your API URL.
