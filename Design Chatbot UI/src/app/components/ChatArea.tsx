import { Send, Sparkles, Paperclip, Image as ImageIcon } from 'lucide-react';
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
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [messageInput, setMessageInput] = useState('');
  const [latestAudioUrl, setLatestAudioUrl] = useState<string | undefined>();
  const [isVoiceMode, setIsVoiceMode] = useState(false);
  const [isVoiceTranscribing, setIsVoiceTranscribing] = useState(false);
  const [selectedLanguage, setSelectedLanguage] = useState<string>(() => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('chatbot_language') || 'en';
    }
    return 'en';
  });

  // Update audio URL when new messages arrive
  useEffect(() => {
    const lastAssistantMessage = [...messages].reverse().find(m => m.role === 'assistant');
    if (lastAssistantMessage?.audio_url) {
      setLatestAudioUrl(lastAssistantMessage.audio_url);
    }
  }, [messages]);

  const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    
    // ✅ FIX #1: Don't allow sending if voice is being transcribed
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

  const handleTranscribed = (text: string) => {
    console.log('[ChatArea] ✓ Transcription complete:', text);
    setMessageInput(text);
    setIsVoiceTranscribing(false);
  };

  const handleTranscribingStart = () => {
    console.log('[ChatArea] 🌹 Transcription starting...');
    setIsVoiceTranscribing(true);
  };

  const handleLanguageChange = (language: string) => {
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
                Ask questions about your crop. Mention the crop name or I'll help you identify it.
              </motion.p>
              <motion.p
                className="text-sm opacity-40"
                style={{ color: 'var(--zinc-dust)' }}
                initial={{ opacity: 0 }}
                animate={{ opacity: 0.4 }}
                transition={{ delay: 0.5 }}
              >
                Example: "How should I care for my wheat?" or "When to harvest rice?"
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
                    {message.videoUrl && (
                      <div className="mb-2 rounded-lg overflow-hidden">
                        <video
                          src={message.videoUrl}
                          controls
                          className="w-full rounded-lg"
                          style={{ maxHeight: '300px' }}
                        />
                        {message.videoName && (
                          <div className="flex items-center gap-2 mt-2 text-xs opacity-70">
                            <Video className="w-3 h-3" />
                            <span>{message.videoName}</span>
                          </div>
                        )}
                      </div>
                    )}
                    <p className="relative z-10" style={{ color: 'var(--beluga)' }}>{message.content}</p>
                    {message.audio_url && (
                      <audio
                        src={message.audio_url}
                        controls
                        className="w-full mt-2 h-6 relative z-10"
                      />
                    )}
                    <p className="text-xs mt-2 opacity-50 relative z-10" style={{ color: 'var(--zinc-dust)' }}>
                      {message.timestamp}
                    </p>
                  </motion.div>
                  {message.role === 'user' && (
                    <motion.div
                      className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0"
                      style={{ backgroundColor: 'var(--zinc-dust)' }}
                      whileHover={{ scale: 1.1 }}
                    >
                      <span className="text-sm">👨‍🌾</span>
                    </motion.div>
                  )}
                </motion.div>
              ))}
            </AnimatePresence>

            {/* Typing Indicator */}
            <AnimatePresence>
              {isTyping && (
                <motion.div
                  className="flex gap-4 justify-start"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                >
                  <motion.div
                    className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0"
                    style={{ backgroundColor: 'var(--koopa-green)' }}
                    animate={{
                      scale: [1, 1.1, 1],
                    }}
                    transition={{
                      duration: 1,
                      repeat: Infinity,
                    }}
                  >
                    <span className="text-sm" style={{ color: 'var(--whitent)' }}>🌾</span>
                  </motion.div>
                  <div
                    className="px-4 py-3 rounded-2xl rounded-tl-sm flex gap-1 items-center"
                    style={{ backgroundColor: 'var(--dynamic-black)' }}
                  >
                    {[0, 1, 2].map((i) => (
                      <motion.div
                        key={i}
                        className="w-2 h-2 rounded-full"
                        style={{ backgroundColor: 'var(--koopa-green)' }}
                        animate={{
                          y: [0, -8, 0],
                        }}
                        transition={{
                          duration: 0.6,
                          repeat: Infinity,
                          delay: i * 0.2,
                        }}
                      />
                    ))}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        )}
      </div>

      {/* Input Area */}
      <motion.div
        className="px-8 py-6 border-t backdrop-blur-sm relative z-10"
        style={{ borderColor: 'var(--dynamic-black)' }}
        initial={{ y: 50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5, delay: 0.2 }}
      >
        <form onSubmit={handleSubmit} className="max-w-3xl mx-auto">
          {/* Image preview */}
          <AnimatePresence>
            {selectedImage && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 10 }}
                className="mb-3 px-4 py-2 rounded-lg flex items-center justify-between"
                style={{ backgroundColor: 'var(--dynamic-black)' }}
              >
                <div className="flex items-center gap-2">
                  <ImageIcon className="w-4 h-4" style={{ color: 'var(--koopa-green)' }} />
                  <span className="text-sm" style={{ color: 'var(--beluga)' }}>
                    {selectedImage.name}
                  </span>
                  <span className="text-xs opacity-50" style={{ color: 'var(--zinc-dust)' }}>
                    ({(selectedImage.size / 1024 / 1024).toFixed(2)} MB)
                  </span>
                </div>
                <motion.button
                  type="button"
                  onClick={() => setSelectedImage(null)}
                  className="text-xs px-2 py-1 rounded"
                  style={{ color: 'var(--beluga)' }}
                  whileHover={{ backgroundColor: 'var(--black-lacquer)' }}
                >
                  Remove
                </motion.button>
              </motion.div>
            )}
          </AnimatePresence>

          <motion.div
            className="flex items-center gap-3 px-4 py-3 rounded-full relative overflow-hidden"
            style={{ backgroundColor: 'var(--dynamic-black)' }}
            whileFocus={{ scale: 1.02 }}
          >
            <motion.div
              className="absolute inset-0 opacity-0"
              style={{
                background: 'linear-gradient(90deg, transparent, var(--koopa-green), transparent)',
                opacity: 0.1,
              }}
              animate={{
                x: ['-100%', '200%'],
              }}
              transition={{
                duration: 3,
                repeat: Infinity,
                ease: "linear",
              }}
            />
            
            {/* Image upload button */}
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              onChange={handleImageSelect}
              className="hidden"
            />
            <motion.button
              type="button"
              onClick={handleImageButtonClick}
              className="flex items-center justify-center relative z-10"
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.9 }}
            >
              <ImageIcon
                className="w-5 h-5"
                style={{ color: selectedImage ? 'var(--koopa-green)' : 'var(--zinc-dust)' }}
              />
            </motion.button>

            {/* Voice Controls */}
            <VoiceControls
              onTranscribed={handleTranscribed}
              onTranscribingStart={handleTranscribingStart}
              isDisabled={isTyping}
              audioUrl={latestAudioUrl}
              language={selectedLanguage}
            />

            <input
              type="text"
              value={messageInput}
              onChange={(e) => setMessageInput(e.target.value)}
              placeholder="Type or use voice..."
              className="flex-1 bg-transparent outline-none placeholder:opacity-50 relative z-10"
              style={{ color: 'var(--beluga)' }}
            />
            <motion.button
              type="submit"
              className="w-10 h-10 rounded-full flex items-center justify-center relative overflow-hidden"
              style={{ backgroundColor: 'var(--koopa-green)' }}
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.9 }}
              animate={{
                boxShadow: [
                  '0 0 0 0 rgba(20, 184, 166, 0.7)',
                  '0 0 0 10px rgba(20, 184, 166, 0)',
                ],
              }}
              transition={{
                duration: 1.5,
                repeat: Infinity,
              }}
            >
              <motion.div
                whileHover={{ x: 5 }}
                transition={{ type: "spring", stiffness: 300 }}
              >
                <Send className="w-5 h-5" style={{ color: 'var(--whitent)' }} />
              </motion.div>
            </motion.button>
          </motion.div>
          <motion.p
            className="text-xs mt-3 text-center opacity-50"
            style={{ color: 'var(--zinc-dust)' }}
            initial={{ opacity: 0 }}
            animate={{ opacity: 0.5 }}
            transition={{ delay: 0.5 }}
          >
            Powered by Mistral AI. Always mention your crop or specify it in Admin Panel.
          </motion.p>
        </form>
      </motion.div>
    </div>
  );
}
