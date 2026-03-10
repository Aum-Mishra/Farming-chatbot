import { Mic, StopCircle, Volume2, AlertCircle } from 'lucide-react';
import { motion } from 'motion/react';
import { useRef, useState, forwardRef, useImperativeHandle } from 'react';
import { apiClient } from '../../api/client';

interface VoiceControlsProps {
  onTranscribed?: (text: string) => void;
  onTranscribingStart?: () => void;
  isDisabled?: boolean;
  audioUrl?: string;
  language?: string;
}

// ✅ FIX #2: Using forwardRef to allow parent to reset state
export const VoiceControls = forwardRef<any, VoiceControlsProps>(
  ({ onTranscribed, onTranscribingStart, isDisabled, audioUrl, language = 'en' }: VoiceControlsProps, ref) => {
    const mediaRecorderRef = useRef<MediaRecorder | null>(null);
    const chunksRef = useRef<Blob[]>([]);
    const [isRecording, setIsRecording] = useState(false);
    const [isProcessing, setIsProcessing] = useState(false);
    const [error, setError] = useState<string | null>(null);

    // ✅ FIX#2: Expose reset method to parent component
    useImperativeHandle(ref, () => ({
      resetState: () => {
        setIsRecording(false);
        setIsProcessing(false);
        setError(null);
        chunksRef.current = [];
      }
    }));

    const startRecording = async () => {
      setError(null);
      console.log(`[VoiceControls] 🎤 Starting recording in language: ${language}`);
      
      try {
        console.log('[VoiceControls] Requesting microphone access...');
        const stream = await navigator.mediaDevices.getUserMedia({ 
          audio: {
            echoCancellation: true,
            noiseSuppression: true,
            autoGainControl: true
          }
        });
        
        // ✅ FIX #2: Clear previous chunks to avoid data contamination
        chunksRef.current = [];
        
        const mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });

        mediaRecorder.ondataavailable = (e) => {
          if (e.data.size > 0) {
            chunksRef.current.push(e.data);
          }
        };

        mediaRecorder.onstop = async () => {
          console.log('[VoiceControls] Recording stopped, preparing audio...');
          const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
          const file = new File([blob], 'recording.webm', { type: 'audio/webm' });

          setIsProcessing(true);
          try {
            console.log('[VoiceControls] Audio blob size:', blob.size, 'bytes');
            console.log(`[VoiceControls] ✓ Language for transcription: ${language}`);
            console.log('[VoiceControls] Sending to transcription endpoint...');
            
            // ✅ FIX #2: Explicitly pass language to backend
            const result = await apiClient.transcribeAudio(file, language) as any;
            console.log('[VoiceControls] Transcription result:', result);
            
            if (result?.error) {
              const errorMsg = `Transcription failed: ${result.error}`;
              setError(errorMsg);
              console.error('[VoiceControls] Error from server:', result.error);
              return;
            } 
            
            if (result?.text) {
              console.log(`[VoiceControls] ✓ Transcription successful in ${language}:`, result.text);
              setError(null);
              // ✅ FIX #1: Notify parent that transcription started (for UI state)
              onTranscribingStart?.();
              // ✅ FIX #1: Call callback - parent handles auto-send logic
              onTranscribed?.(result.text);
            } else {
              setError('No text was recognized. Please try again.');
              console.error('[VoiceControls] No text in result');
            }
          } catch (err: any) {
            const errorMsg = err?.message || String(err);
            setError(`Failed to process audio: ${errorMsg}`);
            console.error('[VoiceControls] Transcription error:', err);
          } finally {
            setIsProcessing(false);
            // ✅ FIX #2: Explicitly stop all tracks to prevent audio issues
            stream.getTracks().forEach(track => {
              track.stop();
              console.log('[VoiceControls] Audio track stopped');
            });
          }
        };

        mediaRecorder.onerror = (event) => {
          const errorMsg = `Recording error: ${event.error}`;
          setError(errorMsg);
          console.error('[VoiceControls]', errorMsg);
          setIsRecording(false);
          // ✅ FIX #2: Stop all tracks on error
          stream.getTracks().forEach(track => track.stop());
        };

        mediaRecorder.start();
        mediaRecorderRef.current = mediaRecorder;
        setIsRecording(true);
        console.log('[VoiceControls] ✓ Recording started in language:', language);
      } catch (err: any) {
        const errorMsg = err?.message || 'Failed to access microphone';
        setError(errorMsg);
        console.error('[VoiceControls] Microphone access error:', err);
        setIsRecording(false);
      }
    };

    const stopRecording = () => {
      console.log('[VoiceControls] Stop button clicked');
      if (mediaRecorderRef.current && isRecording) {
        mediaRecorderRef.current.stop();
        setIsRecording(false);
      }
    };

    const playAudio = () => {
      if (audioUrl) {
        console.log('[VoiceControls] Playing audio from:', audioUrl);
        const audio = new Audio(audioUrl);
        audio.play().catch(err => {
          console.error('[VoiceControls] Playback error:', err);
          setError('Failed to play audio');
        });
      }
    };

    return (
      <div className="flex gap-2 items-center">
        {!isRecording ? (
          <motion.button
            onClick={startRecording}
            disabled={isDisabled || isProcessing}
            type="button"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className="p-3 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed transition-all"
            style={{
              backgroundColor: 'rgb(59, 130, 246)',
              color: 'white'
            }}
            title={`Click to record audio query in ${language === 'en' ? 'English' : language === 'hi' ? 'हिंदी' : 'मराठी'}`}
          >
            <Mic className="w-5 h-5" />
          </motion.button>
        ) : (
          <motion.button
            onClick={stopRecording}
            type="button"
            animate={{ scale: [1, 1.1, 1] }}
            transition={{ duration: 1, repeat: Infinity }}
            className="p-3 rounded-lg transition-all"
            style={{
              backgroundColor: 'rgb(239, 68, 68)',
              color: 'white'
            }}
            title={`Recording in ${language === 'en' ? 'English' : language === 'hi' ? 'हिंदी' : 'मराठी'}... Click to stop`}
          >
            <StopCircle className="w-5 h-5" />
          </motion.button>
        )}

        {audioUrl && !isProcessing && !isRecording && (
          <motion.button
            onClick={playAudio}
            type="button"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className="p-3 rounded-lg transition-all"
            style={{
              backgroundColor: 'rgb(34, 197, 94)',
              color: 'white'
            }}
            title="Play audio response"
          >
            <Volume2 className="w-5 h-5" />
          </motion.button>
        )}

        {isProcessing && (
          <div className="flex items-center gap-2 text-sm" style={{ color: 'rgb(59, 130, 246)' }}>
            <motion.div
              animate={{ opacity: [0.5, 1, 0.5] }}
              transition={{ duration: 1.5, repeat: Infinity }}
              className="flex items-center gap-1"
            >
              <div className="w-2 h-2 bg-blue rounded-full animate-pulse" style={{ 
                backgroundColor: 'rgb(59, 130, 246)' 
              }}></div>
              <span className="text-xs">Processing {language === 'en' ? 'English' : language === 'hi' ? 'हिंदी' : 'मराठी'}...</span>
            </motion.div>
          </div>
        )}

        {isRecording && (
          <div className="flex items-center gap-2 text-sm" style={{ color: 'rgb(239, 68, 68)' }}>
            <motion.div
              animate={{ scale: [1, 1.2, 1] }}
              transition={{ duration: 1, repeat: Infinity }}
              className="w-2 h-2 bg-red-600 rounded-full"
              style={{ 
                backgroundColor: 'rgb(239, 68, 68)'
              }}
            ></motion.div>
            <span className="text-xs">
              🎤 Recording in {language === 'en' ? 'English' : language === 'hi' ? 'हिंदी' : 'मराठी'}...
            </span>
          </div>
        )}

        {error && (
          <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            className="flex items-center gap-1 text-xs px-2 py-1 rounded"
            style={{
              color: 'rgb(220, 38, 38)',
              backgroundColor: 'rgb(254, 226, 226)'
            }}
          >
            <AlertCircle className="w-4 h-4" />
            <span>{error}</span>
          </motion.div>
        )}
      </div>
    );
  }
);

VoiceControls.displayName = 'VoiceControls';
