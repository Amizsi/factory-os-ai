"use client";
import { useState, useRef, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { chatSessionAPI, chatMessageAPI } from "@/lib/api";
import { MessageSquare, Send, Bot, User, Plus, Loader2, Sparkles } from "lucide-react";

export default function CopilotPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<any[]>([]);
  const [input, setInput] = useState("");
  const [isThinking, setIsThinking] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  const startNewSession = async () => {
    try {
      const res = await chatSessionAPI.create({ title: "Chat جدید" });
      setSessionId(res.data.id);
      setMessages([]);
    } catch {}
  };

  const sendMessage = async () => {
    if (!input.trim() || !sessionId) return;
    const text = input;
    setInput("");
    setMessages(prev => [...prev, { role: "user", content: text }]);
    setIsThinking(true);
    try {
      const res = await chatSessionAPI.sendMessage(sessionId, { content: text });
      setMessages(prev => [...prev, res.data]);
    } catch {}
    setIsThinking(false);
  };

  useEffect(() => { startNewSession(); }, []);

  return (
    <AppShell>
      <div className="flex h-[calc(100vh-4rem)]" dir="rtl">
        <div className="flex-1 flex flex-col">
          <div className="flex items-center justify-between p-4 border-b">
            <div className="flex items-center gap-2"><MessageSquare className="h-5 w-5 text-violet-500" /><h2 className="font-bold">AI Copilot</h2></div>
            <Button variant="ghost" size="sm" onClick={startNewSession}><Plus className="h-4 w-4 ml-1" /> جدید</Button>
          </div>
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.length === 0 && !isThinking && (
              <div className="text-center py-12"><Bot className="h-12 w-12 mx-auto text-violet-500 mb-4" /><h3 className="font-bold text-lg">از من بپرس!</h3><p className="text-muted-foreground text-sm">هر سوالی درباره کارخانه داری بپرس</p></div>
            )}
            {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === "user" ? "justify-start" : "justify-end"}`}>
                <div className={`max-w-[80%] p-3 rounded-2xl ${m.role === "user" ? "bg-muted" : "bg-violet-100 dark:bg-violet-900/30"}`}>
                  <div className="flex items-center gap-2 mb-1">{m.role === "user" ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4 text-violet-500" />}<span className="text-xs font-medium">{m.role === "user" ? "شما" : "AI"}</span></div>
                  <p className="text-sm whitespace-pre-wrap">{m.content}</p>
                </div>
              </div>
            ))}
            {isThinking && (
              <div className="flex justify-end"><div className="bg-violet-100 dark:bg-violet-900/30 p-3 rounded-2xl"><Loader2 className="h-5 w-5 animate-spin text-violet-500" /></div></div>
            )}
            <div ref={bottomRef} />
          </div>
          <div className="p-4 border-t">
            <div className="flex gap-2">
              <input className="flex-1 p-2 border rounded-lg bg-background" placeholder="سوال خود را بپرسید..." value={input} onChange={e => setInput(e.target.value)} onKeyDown={e => e.key === "Enter" && sendMessage()} />
              <Button onClick={sendMessage} disabled={!input.trim() || isThinking}><Send className="h-4 w-4" /></Button>
            </div>
            <div className="flex gap-2 mt-2">
              {["راندمان خط ۲ را تحلیل کن", "پیش‌بینی مصرف انرژی", "علت کاهش تولید"].map((s, i) => (
                <button key={i} className="text-xs bg-muted px-2 py-1 rounded-full hover:bg-primary/10" onClick={() => { setInput(s); }}>{s}</button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
