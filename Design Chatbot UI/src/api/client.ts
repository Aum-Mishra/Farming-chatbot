const API_BASE_URL = "http://localhost:8000/api";

// Helper to handle fetch errors and log responses
async function handleFetchResponse<T>(response: Response): Promise<T> {
  const contentType = response.headers.get("content-type");
  let data: any;

  try {
    if (contentType?.includes("application/json")) {
      data = await response.json();
    } else {
      data = await response.text();
    }
  } catch (e) {
    console.error("Failed to parse response:", e);
    data = response.statusText;
  }

  if (!response.ok) {
    const errorMessage = typeof data === "object" && data?.error 
      ? data.error 
      : typeof data === "object" ? JSON.stringify(data) : data || response.statusText;
    console.error(`API Error [${response.status}]:`, errorMessage);
    throw new Error(errorMessage);
  }

  return data as T;
}

export const apiClient = {
  // Health check
  async healthCheck() {
    try {
      console.log("[API] Health check...");
      const response = await fetch(`${API_BASE_URL.replace('/api', '')}/docs`, {
        method: "GET",
        headers: { "Accept": "text/html" },
      });
      if (response.ok) {
        console.log("[API] Backend health check passed");
        return { status: "ok" };
      }
      throw new Error("Backend not responding");
    } catch (error) {
      console.error("[API] Health check failed:", error);
      throw error;
    }
  },

  // Chat Endpoints
  async createNewChat(crop?: string) {
    try {
      console.log("[API] Creating new chat...");
      const response = await fetch(`${API_BASE_URL}/chat/new`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ crop: crop || null }),
      });
      const result = await handleFetchResponse(response);
      console.log("[API] New chat created:", result);
      return result;
    } catch (error) {
      console.error("[API] createNewChat failed:", error);
      throw error;
    }
  },

  async sendMessage(sessionId: string, message: string, useVoice: boolean = false, language: string = 'en') {
    try {
      console.log(`[API] Sending message to session ${sessionId}:`, message.substring(0, 50));
      
      // Use AbortController to handle timeout for fetch
      const controller = new AbortController();
      const timeoutId = setTimeout(() => {
        controller.abort();
      }, 90000); // 90 second timeout for LLM response generation (Ollama takes ~40-50s)
      
      try {
        const response = await fetch(`${API_BASE_URL}/chat/send`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            session_id: sessionId,
            message,
            use_voice: useVoice,
            language,
          }),
          signal: controller.signal,
        });
        
        clearTimeout(timeoutId);
        const result = await handleFetchResponse(response);
        console.log("[API] Message response:", result);
        return result;
      } catch (error) {
        clearTimeout(timeoutId);
        if (error instanceof Error && error.name === 'AbortError') {
          throw new Error('Chat response took too long. The LLM might be overloaded.');
        }
        throw error;
      }
    } catch (error) {
      console.error("[API] sendMessage failed:", error);
      throw error;
    }
  },

  async getSession(sessionId: string) {
    try {
      const response = await fetch(`${API_BASE_URL}/chat/session/${sessionId}`);
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("getSession failed:", error);
      throw error;
    }
  },

  async getAllSessions() {
    try {
      const response = await fetch(`${API_BASE_URL}/chat/sessions`);
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("getAllSessions failed:", error);
      throw error;
    }
  },

  async deleteSession(sessionId: string) {
    try {
      const response = await fetch(`${API_BASE_URL}/chat/session/${sessionId}`, {
        method: "DELETE",
      });
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("deleteSession failed:", error);
      throw error;
    }
  },

  async switchCrop(sessionId: string, crop: string) {
    try {
      const response = await fetch(`${API_BASE_URL}/chat/switch-crop`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          crop,
        }),
      });
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("switchCrop failed:", error);
      throw error;
    }
  },

  // Crop Endpoints
  async getAllCrops() {
    try {
      const response = await fetch(`${API_BASE_URL}/crops`);
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("getAllCrops failed:", error);
      throw error;
    }
  },

  async getAvailableCrops() {
    try {
      const response = await fetch(`${API_BASE_URL}/crops/available`);
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("getAvailableCrops failed:", error);
      throw error;
    }
  },

  // Admin Endpoints
  async uploadPDF(crop: string, file: File) {
    try {
      console.log(`[API] Uploading PDF for crop "${crop}":`, file.name);
      const formData = new FormData();
      formData.append("crop", crop);
      formData.append("file", file);

      const response = await fetch(`${API_BASE_URL}/admin/upload-pdf`, {
        method: "POST",
        body: formData,
      });
      
      const result = await handleFetchResponse(response);
      console.log("[API] Upload response:", result);
      return result;
    } catch (error) {
      console.error("uploadPDF failed:", error);
      throw error;
    }
  },

  // Image Analysis Endpoints
  async analyzeImage(sessionId: string, message: string, imageFile: File) {
    try {
      console.log(`[API] Analyzing image for session ${sessionId}`);
      
      const formData = new FormData();
      formData.append("session_id", sessionId);
      formData.append("message", message);
      formData.append("file", imageFile);

      // 120 second timeout for image analysis (includes model inference)
      const controller = new AbortController();
      const timeoutId = setTimeout(() => {
        controller.abort();
      }, 120000);

      try {
        const response = await fetch(`${API_BASE_URL}/image/analyze`, {
          method: "POST",
          body: formData,
          signal: controller.signal,
        });

        clearTimeout(timeoutId);
        const result = await handleFetchResponse(response);
        console.log("[API] Image analysis response:", result);
        return result;
      } catch (error) {
        clearTimeout(timeoutId);
        if (error instanceof Error && error.name === 'AbortError') {
          throw new Error('Image analysis took too long. Please try again.');
        }
        throw error;
      }
    } catch (error) {
      console.error("analyzeImage failed:", error);
      throw error;
    }
  },

  async getCropDocuments(crop: string) {
    try {
      const response = await fetch(`${API_BASE_URL}/admin/crop/${crop}/documents`);
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("getCropDocuments failed:", error);
      throw error;
    }
  },

  async deleteDocument(crop: string, documentName: string) {
    try {
      const response = await fetch(
        `${API_BASE_URL}/admin/crop/${crop}/document/${documentName}`,
        { method: "DELETE" }
      );
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("deleteDocument failed:", error);
      throw error;
    }
  },

  async getAllAdminCrops() {
    try {
      const response = await fetch(`${API_BASE_URL}/admin/crops`);
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("getAllAdminCrops failed:", error);
      throw error;
    }
  },

  async rebuildCropIndex(crop: string) {
    try {
      const response = await fetch(`${API_BASE_URL}/admin/rebuild/${crop}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      });
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("rebuildCropIndex failed:", error);
      throw error;
    }
  },

  async deleteCrop(crop: string) {
    try {
      const response = await fetch(`${API_BASE_URL}/admin/crop/${crop}`, {
        method: "DELETE",
      });
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("deleteCrop failed:", error);
      throw error;
    }
  },

  // Voice Endpoints
  async transcribeAudio(file: File, language: string = 'en') {
    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API_BASE_URL}/speech/transcribe?language=${language}`, {
        method: "POST",
        body: formData,
      });
      return await handleFetchResponse(response);
    } catch (error) {
      console.error("transcribeAudio failed:", error);
      throw error;
    }
  },

  async getAudioFile(filename: string) {
    return `${API_BASE_URL}/speech/audio/${filename}`;
  },
};
