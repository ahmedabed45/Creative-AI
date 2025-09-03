class ProgressTracker:
    def __init__(self): self.progress = {}
    def start_session(self, sid): self.progress[sid]={'pct':0}; return sid
    def update_progress(self,sid,pct,phase): self.progress[sid].update({'pct':pct,'phase':phase})
    def get_progress(self,sid): return self.progress.get(sid, None)
    def complete_session(self,sid,msg): self.progress[sid].update({'pct':100,'phase':msg})
    def error_session(self,sid,msg): self.progress[sid].update({'error':msg})
    def cleanup_session(self,sid): self.progress.pop(sid, None)
