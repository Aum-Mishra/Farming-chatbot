import { useState, useEffect } from 'react';
import { ChatSidebar } from './components/ChatSidebar';
import { ChatArea } from './components/ChatArea';
import { AdminPanel } from './components/AdminPanel';
import { apiClient } from '../api/client';

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: string;
  imageUrl?: string;
  imageName?: string;
  audio_url?: string;
}

interface ChatHistoryItem {
  id: string;
  title: string;
  timestamp: string;
}

interface BackendMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  audio_url?: string;
}

export default function App() {
  const [activeChatId, setActiveChatId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  const [chatHistory, setChatHistory] = useState<ChatHistoryItem[]>([]);
  const [showAdminPanel, setShowAdminPanel] = useState(false);
  const [currentCrop, setCurrentCrop] = useState<string | null>(null);
  const [initError, setInitError] = useState<string | null>(null);
  const [isInitializing, setIsInitializing] = useState(true);

  // Initialize app and create first session
  useEffect(() => {
    const initApp = async () => {
      try {
        console.log('[App] Starting initialization...');
        setIsInitializing(true);
        setInitError(null);
        
        // Step 1: Try to create a chat session
        console.log('[App] Creating chat session...');
        const result = await apiClient.createNewChat();
        
        if (!result.session_id) {
          throw new Error('No session ID returned from backend');
        }
        
        console.log('[App] Session created:', result.session_id);
        setActiveChatId(result.session_id);
        
        // Step 2: Try to load chat history (non-critical)
        try {
          console.log('[App] Loading chat history...');
          const historyResult = await apiClient.getAllSessions();
          if (historyResult.sessions) {
            const history: ChatHistoryItem[] = Object.values(historyResult.sessions).map((session: any) => ({
              id: session.session_id,
              title: session.messages && session.messages.length > 0 
                ? session.messages[0].content.substring(0, 50) + '...'
                : 'New Chat',
              timestamp: new Date(session.created_at).toLocaleString(),
            }));
            setChatHistory(history);
            console.log('[App] Chat history loaded');
          }
        } catch (histErr) {
          console.warn('[App] Failed to load chat history (non-critical):', histErr);
          // Continue anyway - this is not critical
        }
        
        console.log('[App] Initialization complete!');
        setIsInitializing(false);
        
      } catch (err: any) {
        console.error('[App] Initialization failed:', err);
        const errorMsg = err?.message || 'Failed to initialize chatbot. Please make sure backend is running on http://localhost:8000';
        setInitError(errorMsg);
        setIsInitializing(false);
      }
    };

    initApp();
  }, []);

  const loadChatHistory = async () => {
    try {
      const result = await apiClient.getAllSessions();
      if (result.sessions) {
        const history: ChatHistoryItem[] = Object.values(result.sessions).map((session: any) => ({
          id: session.session_id,
          title: session.messages && session.messages.length > 0 
            ? session.messages[0].content.substring(0, 50) + '...'
            : 'New Chat',
          timestamp: new Date(session.created_at).toLocaleString(),
        }));
        setChatHistory(history);
      }
    } catch (err) {
      console.error('Failed to load chat history:', err);
    }
  };

  const loadSessionMessages = async (sessionId: string) => {
    try {
      const result = await apiClient.getSession(sessionId);
      if (result.messages) {
        const convertedMessages: Message[] = result.messages.map((msg: BackendMessage, idx: number) => ({
          id: `msg-${idx}`,
          content: msg.content,
          role: msg.role,
          timestamp: new Date(msg.timestamp).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }),
          audio_url: msg.audio_url,
        }));
        setMessages(convertedMessages);
        setCurrentCrop(result.current_crop);
      }
    } catch (err) {
      console.error('Failed to load session messages:', err);
    }
  };

  const handleSendMessage = async (content: string, imageFile?: File, useVoice?: boolean, language: string = 'en') => {
    if (!activeChatId) {
      console.error('No active chat ID');
      return;
    }
    
    console.log(`[App] Handling message - useVoice: ${useVoice}, language: ${language}`);

    const newUserMessage: Message = {
      id: `msg-${Date.now()}`,
      content,
      role: 'user',
      timestamp: new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }),
      imageUrl: imageFile ? URL.createObjectURL(imageFile) : undefined,
      imageName: imageFile?.name,
    };

    setMessages((prev) => [...prev, newUserMessage]);
    setIsTyping(true);

    try {
      console.log('[App] Sending message:', content.substring(0, 50), 'with image:', imageFile?.name);
      
      // If image file is provided, use image analysis endpoint
      if (imageFile) {
        console.log('[App] Image detected, analyzing...');
        const result = await apiClient.analyzeImage(activeChatId, content, imageFile);
        console.log('[App] Got image analysis result:', result);

        if (result.error) {
          console.error('[App] Backend returned error:', result.error);
          const errorMessage: Message = {
            id: `msg-${Date.now()}-error`,
            content: `Error: ${result.error}`,
            role: 'assistant',
            timestamp: new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }),
          };
          setMessages((prev) => [...prev, errorMessage]);
        } else if (result.rag_response) {
          // Format response with image analysis details
          const formattedResponse = `**${result.identified_label}** (${(result.confidence * 100).toFixed(1)}% confidence)\n\n${result.rag_response}`;
          const aiResponse: Message = {
            id: `msg-${Date.now()}-ai`,
            content: formattedResponse,
            role: 'assistant',
            timestamp: new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }),
            audio_url: result.audio_url,
          };
          setMessages((prev) => [...prev, aiResponse]);
          if (result.crop) {
            setCurrentCrop(result.crop);
          }
        } else {
          console.error('[App] Unexpected image analysis response:', result);
          const errorMessage: Message = {
            id: `msg-${Date.now()}-error`,
            content: 'Unexpected response format from image analysis',
            role: 'assistant',
            timestamp: new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }),
          };
          setMessages((prev) => [...prev, errorMessage]);
        }
      } else {
        // Regular text message (including voice-transcribed messages)
        const result = await apiClient.sendMessage(activeChatId, content, useVoice === true, language);
        console.log('[App] Got result:', result);

        if (result.error) {
          console.error('[App] Backend returned error:', result.error);
          const errorMessage: Message = {
            id: `msg-${Date.now()}-error`,
            content: `Error: ${result.error}`,
            role: 'assistant',
            timestamp: new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }),
          };
          setMessages((prev) => [...prev, errorMessage]);
        } else if (result.response) {
          const aiResponse: Message = {
            id: `msg-${Date.now()}-ai`,
            content: result.response,
            role: 'assistant',
            timestamp: new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }),
            audio_url: result.audio_url,
          };
          setMessages((prev) => [...prev, aiResponse]);
          if (result.crop) {
            setCurrentCrop(result.crop);
          }
        } else {
          console.error('[App] Unexpected response format:', result);
          const errorMessage: Message = {
            id: `msg-${Date.now()}-error`,
            content: 'Unexpected response format from server',
            role: 'assistant',
            timestamp: new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }),
          };
          setMessages((prev) => [...prev, errorMessage]);
        }
      }
    } catch (err: any) {
      console.error('[App] Message send error:', err);
      const errorMessage: Message = {
        id: `msg-${Date.now()}-error`,
        content: `Failed to send message: ${err?.message || 'Unknown error. Make sure backend is running and Ollama is available.'}`,
        role: 'assistant',
        timestamp: new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleNewChat = async () => {
    try {
      const result = await apiClient.createNewChat();
      if (result.session_id) {
        setActiveChatId(result.session_id);
        setMessages([]);
        setCurrentCrop(null);
        setIsTyping(false);
        loadChatHistory();
      }
    } catch (err) {
      console.error('Failed to create new chat:', err);
    }
  };

  const handleChatSelect = async (id: string) => {
    setActiveChatId(id);
    setIsTyping(false);
    await loadSessionMessages(id);
  };

  const handleDeleteChat = async (id: string) => {
    try {
      await apiClient.deleteSession(id);
      loadChatHistory();
      if (activeChatId === id) {
        handleNewChat();
      }
    } catch (err) {
      console.error('Failed to delete chat:', err);
    }
  };

  return (
    <div className="size-full flex" style={{ backgroundColor: 'var(--background)' }}>
      {initError ? (
        <div className="w-full h-full flex items-center justify-center" style={{ backgroundColor: 'var(--background)' }}>
          <div className="text-center max-w-2xl p-8">
            <h1 className="text-3xl font-bold text-red-400 mb-4">⚠️ Connection Error</h1>
            <p className="text-gray-300 mb-6 text-lg font-semibold">{initError}</p>
            <div className="text-sm text-gray-300 space-y-3 mb-8 p-6 rounded-lg text-left" style={{ backgroundColor: 'var(--card)' }}>
              <p className="text-base font-bold text-gray-200 mb-4">Fix the issue with these steps:</p>
              
              <div className="space-y-2">
                <p className="font-semibold">✓ Step 1: Check Backend (Port 8000)</p>
                <p className="p-2 rounded font-mono text-xs ml-4" style={{ backgroundColor: 'var(--input-background)' }}>
                  cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1\backend"<br/>
                  python -m uvicorn main:app --reload --port 8000
                </p>
                <p className="text-gray-400 ml-4 text-xs">Wait for: <span className="font-mono">Application startup complete</span></p>
              </div>
              
              <div className="space-y-2 pt-2">
                <p className="font-semibold">✓ Step 2: Check Ollama (Port 11434)</p>
                <p className="p-2 rounded font-mono text-xs ml-4" style={{ backgroundColor: 'var(--input-background)' }}>
                  ollama serve
                </p>
              </div>
              
              <div className="space-y-2 pt-2">
                <p className="font-semibold">✓ Step 3: Check Frontend is Running</p>
                <p className="ml-4 text-xs">You are on port shown in npm run dev (not 5180)</p>
              </div>
              
              <div className="space-y-2 pt-2">
                <p className="font-semibold">✓ Step 4: Verify Backend is Responding</p>
                <p className="p-2 rounded font-mono text-xs ml-4" style={{ backgroundColor: 'var(--input-background)' }}>
                  python -c "import requests; print(requests.get('http://localhost:8000/api/health').status_code)"
                </p>
                <p className="text-gray-400 ml-4 text-xs">Should output: <span className="font-mono">200</span></p>
              </div>
              
              <div className="pt-4 border-t" style={{ borderColor: 'var(--border)' }}>
                <p className="font-semibold mb-2 text-gray-200">Browser Console (F12):</p>
                <p className="ml-4 text-xs text-gray-400">Check for specific error messages in DevTools → Console tab</p>
              </div>
            </div>
            
            <button
              onClick={() => window.location.reload()}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-semibold"
            >
              Retry Now
            </button>
          </div>
        </div>
      ) : isInitializing ? (
        <div className="w-full h-full flex items-center justify-center" style={{ backgroundColor: 'var(--background)' }}>
          <div className="text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mb-4"></div>
            <p className="text-gray-700 text-lg">Initializing chatbot...</p>
            <p className="text-gray-500 text-sm mt-2">Connecting to backend...</p>
          </div>
        </div>
      ) : (
        <>
          <ChatSidebar
            chatHistory={chatHistory}
            activeChatId={activeChatId}
            onChatSelect={handleChatSelect}
            onNewChat={handleNewChat}
            onDeleteChat={handleDeleteChat}
            onAdminClick={() => setShowAdminPanel(true)}
            currentCrop={currentCrop}
          />
          <AdminPanel
            isOpen={showAdminPanel}
            onClose={() => setShowAdminPanel(false)}
            onUploadSuccess={loadChatHistory}
          />
          <ChatArea messages={messages} onSendMessage={handleSendMessage} isTyping={isTyping} />
        </>
      )}
    </div>
  );
}