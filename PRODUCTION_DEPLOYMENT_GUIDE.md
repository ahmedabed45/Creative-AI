# CreativeStudio AI Backend - Production Deployment Guide

## 🚀 Production WSGI Server Setup

This guide provides comprehensive instructions for deploying the CreativeStudio AI Backend using a free, production-ready WSGI server (Waitress).

## 📋 Prerequisites

### System Requirements
- **Python 3.8+**: Verified and working
- **Virtual Environment**: Already created (`venv/`)
- **Dependencies**: Installed via requirements
- **Disk Space**: ~2GB for AI models
- **RAM**: Minimum 4GB, recommended 8GB+

### Verify Installation
```bash
# Check Python version
python --version

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Verify Waitress installation
python -c "import waitress; print('Waitress installed successfully')"
```

## 🔧 Production Server Options

### Option 1: Waitress WSGI Server (Recommended - FREE)

**Waitress** is a production-ready, pure-Python WSGI server that's:
- ✅ **Free and Open Source**
- ✅ **Cross-platform** (Windows, Linux, macOS)
- ✅ **No external dependencies**
- ✅ **Built-in security features**
- ✅ **Good performance for small to medium applications**

#### Quick Start with Waitress:
```bash
# Start production server
python start_production.py

# Or manually:
python wsgi_server.py
```

#### Configuration Options:
```bash
# Environment variables for customization
HOST=0.0.0.0          # Listen on all interfaces
PORT=8080             # Server port
THREADS=4             # Number of worker threads
```

### Option 2: Gunicorn (Linux/Mac only - FREE)

If you're on Linux/Mac, you can also use Gunicorn:

```bash
# Install Gunicorn
pip install gunicorn

# Start with Gunicorn
gunicorn --bind 0.0.0.0:8080 --workers 4 --timeout 120 app:app
```

### Option 3: uWSGI (Advanced - FREE)

For high-performance deployments:

```bash
# Install uWSGI
pip install uwsgi

# Create uwsgi.ini configuration file
# Start with uWSGI
uwsgi --ini uwsgi.ini
```

## 🏗️ Production Setup Steps

### Step 1: Environment Configuration

1. **Configure Environment Variables**:
   ```bash
   # Edit .env file
   notepad .env  # Windows
   nano .env     # Linux/Mac
   ```

2. **Set Required API Keys**:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   CANVA_API_KEY=your_canva_api_key_here
   ABYSS_ASCENDING_API_KEY=your_abyss_api_key_here
   ```

3. **Production Settings**:
   ```env
   DEBUG=False
   SECRET_KEY=your-secure-secret-key-here
   LOG_LEVEL=INFO
   ```

### Step 2: Start Production Server

#### Method 1: Using Startup Script (Recommended)
```bash
python start_production.py
```

#### Method 2: Direct Waitress Launch
```bash
python wsgi_server.py
```

#### Method 3: Custom Configuration
```bash
# Set custom port and threads
set PORT=9000
set THREADS=8
python wsgi_server.py
```

### Step 3: Verify Deployment

1. **Health Check**:
   ```bash
   curl http://localhost:8080/api/health
   ```

2. **Test API Endpoints**:
   ```bash
   # Test character generation
   curl -X POST -H "Content-Type: application/json" \
     -d '{"description":"A brave warrior","style":"fantasy"}' \
     http://localhost:8080/api/generate-character
   ```

## 🔒 Security Considerations

### Production Security Checklist:
- ✅ Set strong `SECRET_KEY` in .env
- ✅ Disable debug mode (`DEBUG=False`)
- ✅ Configure proper CORS origins
- ✅ Use HTTPS in production (reverse proxy)
- ✅ Implement rate limiting
- ✅ Regular security updates

### Reverse Proxy Setup (Optional):

For HTTPS and additional security, use Nginx or Apache:

```nginx
# Nginx configuration example
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 📊 Performance Optimization

### Waitress Configuration:
```python
# In wsgi_server.py, adjust these settings:
serve(
    app,
    host='0.0.0.0',
    port=8080,
    threads=4,                    # Increase for more concurrent requests
    cleanup_interval=30,          # Memory cleanup frequency
    channel_timeout=120,          # Request timeout
    max_request_body_size=1GB,    # Max file upload size
)
```

### System Optimization:
- **CPU**: More cores = higher thread count
- **RAM**: 8GB+ recommended for AI models
- **Storage**: SSD recommended for model loading
- **Network**: Stable internet for model downloads

## 🔍 Monitoring and Logging

### Log Files:
- **Application Logs**: `logs/app.log`
- **Access Logs**: Console output
- **Error Logs**: Console output + log file

### Health Monitoring:
```bash
# Continuous health check
while true; do
  curl -s http://localhost:8080/api/health | jq '.status'
  sleep 30
done
```

## 🚨 Troubleshooting

### Common Issues:

1. **Port Already in Use**:
   ```bash
   # Change port
   set PORT=8081
   python wsgi_server.py
   ```

2. **Memory Issues**:
   ```bash
   # Reduce threads
   set THREADS=2
   python wsgi_server.py
   ```

3. **Model Download Timeouts**:
   - Ensure stable internet connection
   - Models are cached after first download
   - Check `models_cache/` directory

4. **Permission Errors**:
   ```bash
   # Ensure write permissions
   chmod 755 uploads/ outputs/ logs/
   ```

## 🌐 Deployment Platforms

### Free Hosting Options:

1. **Railway** (Recommended):
   - Free tier available
   - Easy Python deployment
   - Automatic HTTPS

2. **Render**:
   - Free tier with limitations
   - Good for small applications

3. **Heroku** (Limited free tier):
   - Easy deployment
   - Add-ons available

### VPS Options (Paid but affordable):

1. **DigitalOcean Droplets**: $5/month
2. **Linode**: $5/month
3. **Vultr**: $2.50/month
4. **AWS EC2 t2.micro**: Free tier available

## 📈 Scaling Considerations

### Horizontal Scaling:
- Load balancer + multiple instances
- Shared database/storage
- Container orchestration (Docker + Kubernetes)

### Vertical Scaling:
- Increase server resources
- Optimize thread/worker count
- Database optimization

## 🔄 Maintenance

### Regular Tasks:
- Monitor log files
- Update dependencies
- Backup project data
- Monitor disk space
- Security updates

### Automated Deployment:
```bash
# Create deployment script
#!/bin/bash
git pull origin main
pip install -r requirements.txt
python wsgi_server.py
```

## 📞 Support

For issues or questions:
1. Check logs in `logs/app.log`
2. Verify environment configuration
3. Test with simplified demo version
4. Check system resources

---

## 🎯 Quick Start Summary

1. **Setup**: `python start_production.py`
2. **Configure**: Edit `.env` file with API keys
3. **Deploy**: Server runs on `http://localhost:8080`
4. **Monitor**: Check `http://localhost:8080/api/health`
5. **Scale**: Adjust threads/resources as needed

**Your CreativeStudio AI Backend is now production-ready! 🚀**
