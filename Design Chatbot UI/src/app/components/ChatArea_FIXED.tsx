import { Send, Sparkles, Paperclip, Image as ImageIcon, Mic } from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';
import { useRef, useState, useEffect } from 'react';
import { VoiceControls } from './VoiceControls';
import { LanguageSelector } from './LanguageSelector';

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: string;
  imageUrl?: string;
  imageName?: string;
  audio_url?: string;
}

interface ChatAreaProps {
  messages: Message[];
  onSendMessage: (message: string, imageFile?: File, useVoice?: boolean, language?: string) => void;
  isTyping?: boolean;
}

export function ChatArea({ messages, onSendMessage, isTyping }: ChatAreaProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const voiceControlsRef = useRef<any>(null);
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [messageInput, setMessageInput] = useState('');
  const [latestAudioUrl, setLatestAudioUrl] = useState<string | undefined>();
  const [selectedLanguage, setSelectedLanguage] = useState<string>(() => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('chatbot_language') || 'en';
    }
    return 'en';
  });
  // ✅ FIX #1: Track if we're in voice transcription mode to prevent auto-send conflicts
  const [isVoiceTranscribing, setIsVoiceTranscribing] = useState(false);

  // Update audio URL when new messages arrive
  useEffect(() => {
    const lastAssistantMessage = [...messages].reverse().find(m => m.role === 'assistant');
    if (lastAssistantMessage?.audio_url) {
      setLatestAudioUrl(lastAssistantMessage.audio_url);
    }
  }, [messages]);

  const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    
    // ✅ FIX #1: Don't allow sending if voice is being transcribed - prevents auto-record
    if (isVoiceTranscribing) {
      console.warn('[ChatArea] Cannot send message while voice is being transcribed');
      return;
    }

    if (messageInput.trim() || selectedImage) {
      onSendMessage(messageInput || 'Image uploaded', selectedImage || undefined, false, selectedLanguage);
      setMessageInput('');
      setSelectedImage(null);
    }
  };

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && file.type.startsWith('image/')) {
      setSelectedImage(file);
    }
  };

  const handleImageButtonClick = () => {
    fileInputRef.current?.click();
  };

  // ✅ FIX #1: Improved transcription handler - no auto-send, let user review
  // Users must manually press send button after voice transcription
  const handleTranscribed = (text: string) => {
    console.log('[ChatArea] ✓ Transcription complete:', text);
    setMessageInput(text);
    setIsVoiceTranscribing(false); // ✅ Clear transcription flag
    // NO auto-send - user must press send button manually
  };

  const handleTranscribingStart = () => {
    console.log('[ChatArea] Starting voice transcription...');
    setIsVoiceTranscribing(true);
  };

  const handleLanguageChange = (language: string) => {
    console.log('[ChatArea] Language changed to:', language);
    setSelectedLanguage(language);
  };

  return (
    <div className="flex-1 h-screen flex flex-col relative overflow-hidden" style={{ backgroundColor: 'var(--background)' }}>
      {/* Animated background effects */}
      <motion.div
        className="absolute top-0 left-1/4 w-96 h-96 rounded-full blur-[100px] opacity-10"
        style={{ backgroundColor: 'var(--koopa-green)' }}
        animate={{
          x: [0, 100, 0],
          y: [0, 50, 0],
          scale: [1, 1.2, 1],
        }}
        transition={{
          duration: 8,
          repeat: Infinity,
          ease: "easeInOut",
        }}
      />
      <motion.div
        className="absolute bottom-0 right-1/4 w-96 h-96 rounded-full blur-[100px] opacity-10"
        style={{ backgroundColor: 'var(--koopa-green)' }}
        animate={{
          x: [0, -100, 0],
          y: [0, -50, 0],
          scale: [1, 1.3, 1],
        }}
        transition={{
          duration: 10,
          repeat: Infinity,
          ease: "easeInOut",
        }}
      />

      {/* Header */}
      <motion.div
        className="px-8 py-4 border-b backdrop-blur-sm relative z-10"
        style={{ borderColor: 'var(--dynamic-black)' }}
        initial={{ y: -50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5 }}
      >
        <div className="flex items-center gap-4 justify-between">
          <div className="flex items-center gap-2">
            <motion.div
              animate={{
                rotate: [0, 360],
              }}
              transition={{
                duration: 3,
                repeat: Infinity,
                ease: "linear",
              }}
            >
              <Sparkles className="w-5 h-5" style={{ color: 'var(--koopa-green)' }} />
            </motion.div>
            <h2 className="text-xl" style={{ color: 'var(--beluga)' }}>Farmer AI Chatbot</h2>
            <motion.div
              className="ml-2 px-2 py-1 rounded-full text-xs"
              style={{ backgroundColor: 'var(--koopa-green)', color: 'var(--whitent)' }}
              animate={{
                opacity: [0.7, 1, 0.7],
              }}
              transition={{
                duration: 2,
                repeat: Infinity,
              }}
            >
              Online
            </motion.div>
          </div>
          <LanguageSelector selectedLanguage={selectedLanguage} onLanguageChange={handleLanguageChange} />
        </div>
      </motion.div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-8 py-6 relative z-10">
        {messages.length === 0 ? (
          <motion.div
            className="h-full flex items-center justify-center"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.6 }}
          >
            <div className="text-center max-w-2xl">
              <motion.div
                animate={{
                  y: [0, -10, 0],
                }}
                transition={{
                  duration: 3,
                  repeat: Infinity,
                  ease: "easeInOut",
                }}
              >
                <h1 className="text-3xl mb-4" style={{ color: 'var(--beluga)' }}>
                  Welcome to Crop AI Assistant
                </h1>
              </motion.div>
              <motion.p
                className="opacity-60 mb-4"
                style={{ color: 'var(--zinc-dust)' }}
                initial={{ opacity: 0 }}
                animate={{ opacity: 0.6 }}
                transition={{ delay: 0.3 }}
              >
                Ask questions about your crop in {selectedLanguage === 'en' ? 'English' : selectedLanguage === 'hi' ? 'Hindi' : 'Marathi'}. Mention the crop name or I'll help you identify it.
              </motion.p>
              <motion.p
                className="text-sm opacity-40"
                style={{ color: 'var(--zinc-dust)' }}
                initial={{ opacity: 0 }}
                animate={{ opacity: 0.4 }}
                transition={{ delay: 0.5 }}
              >
                💡 Tip: Use microphone button only to record voice. Press send button to transmit.
              </motion.p>
            </div>
          </motion.div>
        ) : (
          <div className="max-w-3xl mx-auto space-y-6">
            <AnimatePresence>
              {messages.map((message, index) => (
                <motion.div
                  key={message.id}
                  className={`flex gap-4 ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  initial={{ opacity: 0, y: 20, scale: 0.9 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.9 }}
                  transition={{ duration: 0.4, delay: index * 0.05 }}
                >
                  {message.role === 'assistant' && (
                    <motion.div
                      className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 relative overflow-hidden"
                      style={{ backgroundColor: 'var(--koopa-green)' }}
                      whileHover={{ scale: 1.1 }}
                      animate={{
                        boxShadow: [
                          '0 0 0 0 rgba(20, 184, 166, 0.4)',
                          '0 0 0 10px rgba(20, 184, 166, 0)',
                        ],
                      }}
                      transition={{
                        duration: 1.5,
                        repeat: Infinity,
                      }}
                    >
                      <span className="text-sm" style={{ color: 'var(--whitent)' }}>🌾</span>
                    </motion.div>
                  )}
                  <motion.div
                    className={`max-w-[70%] px-4 py-3 rounded-2xl relative overflow-hidden ${
                      message.role === 'user' ? 'rounded-tr-sm' : 'rounded-tl-sm'
                    }`}
                    style={{
                      backgroundColor: message.role === 'user' ? 'var(--koopa-green)' : 'var(--dynamic-black)',
                    }}
                    whileHover={{
                      scale: 1.02,
                      boxShadow: message.role === 'user'
                        ? '0 4px 20px rgba(20, 184, 166, 0.3)'
                        : '0 4px 20px rgba(0, 0, 0, 0.5)',
                    }}
                  >
                    <motion.div
                      className="absolute inset-0 opacity-0 hover:opacity-10"
                      style={{ backgroundColor: 'var(--koopa-green)' }}
                    />
                    <div className="relative z-10">
                      <p
                        className="text-sm leading-relaxed"
                        style={{ color: message.role === 'user' ? 'var(--whitent)' : 'var(--beluga)' }}
                        dangerouslySetInnerHTML={{
                          __html: message.content
                            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                            .replace(/__(.*?)__/g, '<em>$1</em>')
                            .replace(/\n/g, '<br />')
                        }}
                      />
                      {message.audio_url && message.role === 'assistant' && (
                        <motion.button
                          onClick={() => {
                            const audio = new Audio(message.audio_url);
                            audio.play();
                          }}
                          whileHover={{ scale: 1.05 }}
                          whileTap={{ scale: 0.95 }}
                          className="mt-3 px-3 py-1 rounded text-xs flex items-center gap-1"
                          style={{
                            backgroundColor: 'var(--koopa-green)',
                            color: 'var(--whitent)',
                          }}
                        >
                          🔊 Play
                        </motion.button>
                      )}
                    </div>
                  </motion.div>
                </motion.div>
              ))}
            </AnimatePresence>

            {isTyping && (
              <motion.div
                className="flex gap-4 justify-start"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <div
                  className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0"
                  style={{ backgroundColor: 'var(--koopa-green)' }}
                >
                  <span className="text-sm" style={{ color: 'var(--whitent)' }}>🤖</span>
                </div>
                <div
                  className="px-4 py-3 rounded-2xl rounded-tl-sm"
                  style={{ backgroundColor: 'var(--dynamic-black)' }}
                >
                  <motion.div
                    className="flex gap-1"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                  >
                    <motion.div
                      className="w-2 h-2 rounded-full"
                      style={{ backgroundColor: 'var(--koopa-green)' }}
                      animate={{ y: [0, -8, 0] }}
                      transition={{ duration: 0.6, repeat: Infinity }}
                    />
                    <motion.div
                      className="w-2 h-2 rounded-full"
                      style={{ backgroundColor: 'var(--koopa-green)' }}
                      animate={{ y: [0, -8, 0] }}
                      transition={{ duration: 0.6, repeat: Infinity, delay: 0.1 }}
                    />
                    <motion.div
                      className="w-2 h-2 rounded-full"
                      style={{ backgroundColor: 'var(--koopa-green)' }}
                      animate={{ y: [0, -8, 0] }}
                      transition={{ duration: 0.6, repeat: Infinity, delay: 0.2 }}
                    />
                  </motion.div>
                </div>
              </motion.div>
            )}
          </div>
        )}
      </div>

      {/* Input Area */}
      <motion.div
        className="p-6 border-t backdrop-blur-sm relative z-10"
        style={{ borderColor: 'var(--dynamic-black)' }}
        initial={{ y: 50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5, delay: 0.2 }}
      >
        <form onSubmit={handleSubmit} className="max-w-3xl mx-auto space-y-3">
          {/* Selected Image Preview */}
          {selectedImage && (
            <motion.div
              className="flex items-center gap-2 px-3 py-2 rounded-lg"
              style={{ backgroundColor: 'var(--dynamic-black)' }}
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
            >
              <ImageIcon className="w-4 h-4" style={{ color: 'var(--koopa-green)' }} />
              <span className="text-sm" style={{ color: 'var(--zinc-dust)' }}>{selectedImage.name}</span>
              <button
                type="button"
                onClick={() => setSelectedImage(null)}
                className="ml-auto text-xs px-2 py-1 rounded"
                style={{ 
                  backgroundColor: 'var(--koopa-green)', 
                  color: 'var(--whitent)' 
                }}
              >
                Remove
              </button>
            </motion.div>
          )}

          {/* Message Input */}
          <div className="flex gap-3">
            <motion.button
              type="button"
              onClick={handleImageButtonClick}
              disabled={isTyping}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="p-3 rounded-lg hover:opacity-80 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
              style={{ 
                backgroundColor: 'var(--dynamic-black)',
                color: 'var(--koopa-green)'
              }}
              title="Upload image for analysis"
            >
              <Paperclip className="w-5 h-5" />
            </motion.button>

            <input
              type="file"
              ref={fileInputRef}
              onChange={handleImageSelect}
              accept="image/*"
              className="hidden"
            />

            <motion.input
              type="text"
              value={messageInput}
              onChange={(e) => setMessageInput(e.target.value)}
              placeholder={`Ask about your crop (Language: ${selectedLanguage === 'en' ? 'English' : selectedLanguage === 'hi' ? 'हिंदी' : 'मराठी'})...`}
              disabled={isTyping || isVoiceTranscribing}
              className="flex-1 px-4 py-3 rounded-lg border transition-all"
              style={{
                backgroundColor: 'var(--dynamic-black)',
                color: 'var(--beluga)',
                borderColor: 'var(--black-lacquer)',
              }}
              onFocus={(e) => {
                e.currentTarget.style.borderColor = 'var(--koopa-green)';
              }}
              onBlur={(e) => {
                e.currentTarget.style.borderColor = 'var(--black-lacquer)';
              }}
            />

            {/* ✅ FIX #1: Voice Controls with proper state management */}
            <VoiceControls 
              ref={voiceControlsRef}
              onTranscribed={handleTranscribed}
              onTranscribingStart={handleTranscribingStart}
              isDisabled={isTyping || isVoiceTranscribing}
              language={selectedLanguage}
              audioUrl={latestAudioUrl}
            />

            {/* Send Button */}
            <motion.button
              type="submit"
              disabled={(!messageInput.trim() && !selectedImage) || isTyping || isVoiceTranscribing}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="p-3 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed transition-all"
              style={{ 
                backgroundColor: 'var(--koopa-green)',
                color: 'var(--whitent)'
              }}
              title="Send message (Ctrl/Cmd + Enter)"
            >
              <Send className="w-5 h-5" />
            </motion.button>
          </div>

          {/* Helper Text */}
          {isVoiceTranscribing && (
            <motion.p
              className="text-xs"
              style={{ color: 'var(--koopa-green)' }}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
            >
              🎤 Voice transcribed! Please review and press Send button to transmit.
            </motion.p>
          )}
        </form>
      </motion.div>
    </div>
  );
}
