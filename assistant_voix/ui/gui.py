"""
Graphical User Interface for the Voice Assistant using Tkinter.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
from typing import Optional, Callable


class VoiceAssistantGUI:
    """GUI for the voice assistant."""
    
    def __init__(self, start_callback: Optional[Callable] = None,
                 stop_callback: Optional[Callable] = None):
        """
        Initialize GUI.
        
        Args:
            start_callback: Function to call when starting assistant
            stop_callback: Function to call when stopping assistant
        """
        self.start_callback = start_callback
        self.stop_callback = stop_callback
        
        self.root = tk.Tk()
        self.root.title("Assistant Vocal Linux")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        self.is_running = False
        self.is_listening = False
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create GUI widgets."""
        # Header
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🎤 Assistant Vocal Linux",
            font=("Arial", 20, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack(pady=20)
        
        # Status frame
        status_frame = tk.Frame(self.root, bg="#ecf0f1", height=60)
        status_frame.pack(fill=tk.X)
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(
            status_frame,
            text="⚫ Arrêté",
            font=("Arial", 14),
            bg="#ecf0f1",
            fg="#e74c3c"
        )
        self.status_label.pack(pady=15)
        
        # Control buttons
        control_frame = tk.Frame(self.root, bg="white")
        control_frame.pack(pady=20)
        
        self.start_button = tk.Button(
            control_frame,
            text="▶️ Démarrer",
            font=("Arial", 12, "bold"),
            bg="#27ae60",
            fg="white",
            width=15,
            height=2,
            command=self._on_start
        )
        self.start_button.grid(row=0, column=0, padx=10)
        
        self.stop_button = tk.Button(
            control_frame,
            text="⏹️ Arrêter",
            font=("Arial", 12, "bold"),
            bg="#e74c3c",
            fg="white",
            width=15,
            height=2,
            command=self._on_stop,
            state=tk.DISABLED
        )
        self.stop_button.grid(row=0, column=1, padx=10)
        
        # Transcript area
        transcript_frame = tk.LabelFrame(
            self.root,
            text="📝 Transcription",
            font=("Arial", 11, "bold"),
            bg="white"
        )
        transcript_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.transcript_text = scrolledtext.ScrolledText(
            transcript_frame,
            font=("Courier", 10),
            bg="#f8f9fa",
            fg="#2c3e50",
            wrap=tk.WORD,
            height=10
        )
        self.transcript_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Footer
        footer_frame = tk.Frame(self.root, bg="#ecf0f1", height=30)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        footer_frame.pack_propagate(False)
        
        footer_label = tk.Label(
            footer_frame,
            text="Version 2.0 - Refactorisé",
            font=("Arial", 9),
            bg="#ecf0f1",
            fg="#7f8c8d"
        )
        footer_label.pack(pady=5)
    
    def _on_start(self):
        """Handle start button click."""
        self.is_running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.update_status("🟢 En cours", "#27ae60")
        
        if self.start_callback:
            threading.Thread(target=self.start_callback, daemon=True).start()
    
    def _on_stop(self):
        """Handle stop button click."""
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.update_status("⚫ Arrêté", "#e74c3c")
        
        if self.stop_callback:
            self.stop_callback()
    
    def update_status(self, text: str, color: str = "#3498db"):
        """Update status label."""
        self.status_label.config(text=text, fg=color)
    
    def set_listening(self, is_listening: bool):
        """Update listening status."""
        self.is_listening = is_listening
        if is_listening:
            self.update_status("🎧 Écoute active", "#3498db")
        else:
            self.update_status("💤 En attente", "#f39c12")
    
    def add_transcript(self, text: str, prefix: str = ""):
        """Add text to transcript."""
        # Remove any partial text first if exists (simulated by logic in update_partial)
        self.transcript_text.insert(tk.END, f"{prefix}{text}\n")
        self.transcript_text.see(tk.END)
        
    def update_partial_transcript(self, text: str):
        """Update partial transcript (real-time feedback)."""
        # This is a bit tricky with ScrolledText. 
        # Ideally we'd have a separate label for partial text.
        # For now, let's update the status label or a simplified approach.
        if text:
            self.update_status(f"👂 ... {text}", "#f39c12")
    
    def clear_transcript(self):
        """Clear transcript."""
        self.transcript_text.delete(1.0, tk.END)
    
    def run(self):
        """Run the GUI main loop."""
        self.root.mainloop()
    
    def close(self):
        """Close the GUI."""
        self.root.quit()
        self.root.destroy()
