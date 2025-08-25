#!/usr/bin/env python3
"""
Production WSGI Server for CreativeStudio AI Backend
Using Waitress - A production-ready pure-Python WSGI server
"""

import os
import sys
from waitress import serve
from app import app

def main():
    """Main function to start the production WSGI server"""
    
    # Configuration
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 8080))
    threads = int(os.getenv('THREADS', 4))
    
    print("🚀 Starting CreativeStudio AI Backend with Waitress WSGI Server...")
    print("=" * 60)
    print(f"📊 Host: {host}")
    print(f"🔌 Port: {port}")
    print(f"🧵 Threads: {threads}")
    print(f"🌐 URL: http://{host}:{port}")
    print("=" * 60)
    
    try:
        # Start Waitress WSGI server
        serve(
            app,
            host=host,
            port=port,
            threads=threads,
            # Production settings
            cleanup_interval=30,
            channel_timeout=120,
            max_request_body_size=1073741824,  # 1GB
            # Security settings
            expose_tracebacks=False,
            # Performance settings
            asyncore_use_poll=True,
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Server error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
