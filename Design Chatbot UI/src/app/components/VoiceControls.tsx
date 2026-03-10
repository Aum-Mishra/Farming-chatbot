import { Mic, StopCircle, Volume2, AlertCircle } from 'lucide-react';
import { motion } from 'motion/react';
import { useRef, useState } from 'react';
import { apiClient } from '../../api/client';

interface VoiceControlsProps {
  onTranscribed?: (text: string) => void;
  onTranscribingStart?: () => void;
  isDisabled?: boolean;
  audioUrl?: string;
  language?: string;
}

export function VoiceControls({ onTranscribed, onTranscribingStart, isDisabled, audioUrl, language = 'en' }: VoiceControlsProps) {
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const startRecording = async () => {
    setError(null);
    try {
      console.log('[VoiceControls] Requesting microphone access...');
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true
        }
      });
      
      const mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });

      chunksRef.current = [];

      mediaRecorder.onstart = () => {
        console.log('[VoiceControls] ✓ Recording started in language:', language);
        onTranscribingStart?.();
      };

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
          
          const result = await apiClient.transcribeAudio(file, language) as any;
          console.log('[VoiceControls] Transcription result:', result);
          
          if (result?.error) {
            setError(`Transcription failed: ${result.error}`);
            console.error('[VoiceControls] Error from server:', result.error);
            return;
          }
          
          if (result?.text) {
            console.log(`[VoiceControls] ✓ Transcription successful in ${language}:`, result.text);
            setError(null);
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
        }

        // Stop all tracks
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.onerror = (event) => {
        const errorMsg = `Recording error: ${event.error}`;
        setError(errorMsg);
        console.error('[VoiceControls]', errorMsg);
      };

      mediaRecorder.start();
      mediaRecorderRef.current = mediaRecorder;
      setIsRecording(true);
      console.log('[VoiceControls] ✓ Recording started');
    } catch (err: any) {
      const errorMsg = err?.message || 'Failed to access microphone';
      setError(errorMsg);
      console.error('[VoiceControls] Microphone access error:', err);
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
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="p-2 rounded-lg bg-blue-500 hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          title="Click to record audio query"
        >
          <Mic className="w-5 h-5 text-white" />
        </motion.button>
      ) : (
        <motion.button
          onClick={stopRecording}
          animate={{ scale: [1, 1.1, 1] }}
          transition={{ duration: 1, repeat: Infinity }}
          className="p-2 rounded-lg bg-red-500 hover:bg-red-600 transition-colors"
          title="Click to stop recording"
        >
          <StopCircle className="w-5 h-5 text-white" />
        </motion.button>
      )}

      {audioUrl && !isProcessing && !isRecording && (
        <motion.button
          onClick={playAudio}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="p-2 rounded-lg bg-green-500 hover:bg-green-600 transition-colors"
          title="Play audio response"
        >
          <Volume2 className="w-5 h-5 text-white" />
        </motion.button>
      )}

      {isProcessing && (
        <div className="flex items-center gap-2 text-sm text-blue-600">
          <motion.div
            animate={{ opacity: [0.5, 1, 0.5] }}
            transition={{ duration: 1.5, repeat: Infinity }}
            className="flex items-center gap-1"
          >
            <div className="w-2 h-2 bg-blue-600 rounded-full animate-pulse"></div>
            Processing...
          </motion.div>
        </div>
      )}

      {isRecording && (
        <div className="flex items-center gap-2 text-sm text-red-600">
          <motion.div
            animate={{ scale: [1, 1.2, 1] }}
            transition={{ duration: 1, repeat: Infinity }}
            className="w-2 h-2 bg-red-600 rounded-full"
          ></motion.div>
          Recording...
        </div>
      )}

      {error && (
        <motion.div
          initial={{ opacity: 0, x: -10 }}
          animate={{ opacity: 1, x: 0 }}
          className="flex items-center gap-1 text-xs text-red-600 bg-red-50 px-2 py-1 rounded"
        >
          <AlertCircle className="w-4 h-4" />
          <span>{error}</span>
        </motion.div>
      )}
    </div>
  );
}
