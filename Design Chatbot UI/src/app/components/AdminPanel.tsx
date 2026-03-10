import { Upload, X, Loader, Trash2, RefreshCw, FolderOpen, Database } from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';
import { useState, useEffect } from 'react';
import { apiClient } from '../../api/client';

interface CropInfo {
  name: string;
  num_pdfs: number;
  num_chunks: number;
  index_size: number;
  pdf_files: string[];
}

interface AdminPanelProps {
  isOpen: boolean;
  onClose: () => void;
  onUploadSuccess?: () => void;
}

export function AdminPanel({ isOpen, onClose, onUploadSuccess }: AdminPanelProps) {
  const [crops, setCrops] = useState<CropInfo[]>([]);
  const [selectedCrop, setSelectedCrop] = useState<CropInfo | null>(null);
  const [newCropName, setNewCropName] = useState('');
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const [activeTab, setActiveTab] = useState<'upload' | 'manage'>('upload');

  // Load crops on mount
  useEffect(() => {
    if (isOpen) {
      loadCrops();
    }
  }, [isOpen]);

  const loadCrops = async () => {
    try {
      const result = await apiClient.getAllAdminCrops() as any;
      if (result?.crops) {
        setCrops(result.crops);
        if (result.crops.length > 0 && !selectedCrop) {
          setSelectedCrop(result.crops[0]);
        }
      }
    } catch (err) {
      console.error('Failed to load crops:', err);
      setMessage({ type: 'error', text: 'Failed to load crops' });
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && file.name.endsWith('.pdf')) {
      setUploadFile(file);
      setMessage(null);
    } else {
      setMessage({ type: 'error', text: 'Only PDF files are allowed' });
    }
  };

  const handleUploadPDF = async () => {
    if (!uploadFile || !newCropName.trim()) {
      setMessage({ type: 'error', text: 'Please enter crop name and select a PDF file' });
      return;
    }

    try {
      setIsLoading(true);
      const cropName = newCropName.toLowerCase().replace(/\s+/g, '');
      
      const result = await apiClient.uploadPDF(cropName, uploadFile) as any;

      if (result?.status === 'uploaded') {
        setMessage({ type: 'success', text: `PDF uploaded successfully for ${cropName}` });
        setNewCropName('');
        setUploadFile(null);
        await loadCrops();
        onUploadSuccess?.();
        setTimeout(() => setMessage(null), 2000);
      } else {
        setMessage({ type: 'error', text: result?.error || 'Upload failed' });
      }
    } catch (err: any) {
      setMessage({ type: 'error', text: err.message || 'Upload failed' });
    } finally {
      setIsLoading(false);
    }
  };

  const handleDeleteDocument = async (cropName: string, docName: string) => {
    if (!confirm(`Delete ${docName} from ${cropName}?`)) return;

    try {
      setIsLoading(true);
      const result = await apiClient.deleteDocument(cropName, docName) as any;

      if (result?.status === 'deleted') {
        setMessage({ type: 'success', text: `Document deleted and index rebuilt` });
        await loadCrops();
        setTimeout(() => setMessage(null), 2000);
      }
    } catch (err) {
      setMessage({ type: 'error', text: 'Failed to delete document' });
    } finally {
      setIsLoading(false);
    }
  };

  const handleRebuildIndex = async (cropName: string) => {
    if (!confirm(`Rebuild FAISS index for ${cropName}?`)) return;

    try {
      setIsLoading(true);
      const result = await apiClient.rebuildCropIndex(cropName) as any;

      if (result?.status === 'rebuilt') {
        setMessage({ type: 'success', text: `Index rebuilt: ${result?.num_chunks} chunks` });
        await loadCrops();
        setTimeout(() => setMessage(null), 2000);
      }
    } catch (err) {
      setMessage({ type: 'error', text: 'Failed to rebuild index' });
    } finally {
      setIsLoading(false);
    }
  };

  const handleDeleteCrop = async (cropName: string) => {
    if (!confirm(`Delete entire crop "${cropName}" and ALL its data? This cannot be undone.`)) return;

    try {
      setIsLoading(true);
      const result = await apiClient.deleteCrop(cropName) as any;

      if (result?.status === 'deleted') {
        setMessage({ type: 'success', text: `Crop "${cropName}" deleted successfully` });
        if (selectedCrop?.name === cropName) {
          setSelectedCrop(null);
        }
        await loadCrops();
        setTimeout(() => setMessage(null), 2000);
      }
    } catch (err) {
      setMessage({ type: 'error', text: 'Failed to delete crop' });
    } finally {
      setIsLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 bg-black/70 z-50 flex items-center justify-center backdrop-blur-sm"
    >
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.9, opacity: 0 }}
        transition={{ type: "spring", damping: 25, stiffness: 300 }}
        className="w-full max-w-3xl mx-4 rounded-xl overflow-hidden shadow-2xl"
        style={{
          backgroundColor: 'var(--dynamic-black)',
          border: '1px solid var(--black-lacquer)',
        }}
      >
        {/* Header */}
        <motion.div
          className="p-6 border-b relative overflow-hidden"
          style={{ borderColor: 'var(--black-lacquer)' }}
        >
          <motion.div
            className="absolute inset-0 opacity-10"
            style={{
              background: 'linear-gradient(90deg, var(--koopa-green), transparent)',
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
          <div className="flex justify-between items-center relative z-10">
            <div>
              <h2 className="text-2xl font-bold" style={{ color: 'var(--koopa-green)' }}>
                Admin Panel
              </h2>
              <p className="text-sm mt-1" style={{ color: 'var(--zinc-dust)' }}>
                Manage crop documents and FAISS indexes
              </p>
            </div>
            <motion.button
              onClick={onClose}
              className="p-2 rounded-lg hover:bg-opacity-20"
              style={{ backgroundColor: 'var(--koopa-green)' }}
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.95 }}
            >
              <X className="w-6 h-6" style={{ color: 'var(--whitent)' }} />
            </motion.button>
          </div>
        </motion.div>

        {/* Tabs */}
        <div className="flex border-b" style={{ borderColor: 'var(--black-lacquer)' }}>
          <motion.button
            onClick={() => setActiveTab('upload')}
            className="flex-1 py-4 font-medium transition-colors relative"
            style={{
              color: activeTab === 'upload' ? 'var(--koopa-green)' : 'var(--zinc-dust)',
            }}
          >
            <Upload className="w-4 h-4 inline mr-2" />
            Upload PDF
            {activeTab === 'upload' && (
              <motion.div
                layoutId="activeTab"
                className="absolute bottom-0 left-0 right-0 h-1"
                style={{ backgroundColor: 'var(--koopa-green)' }}
              />
            )}
          </motion.button>
          <motion.button
            onClick={() => setActiveTab('manage')}
            className="flex-1 py-4 font-medium transition-colors relative"
            style={{
              color: activeTab === 'manage' ? 'var(--koopa-green)' : 'var(--zinc-dust)',
            }}
          >
            <FolderOpen className="w-4 h-4 inline mr-2" />
            Manage Crops
            {activeTab === 'manage' && (
              <motion.div
                layoutId="activeTab"
                className="absolute bottom-0 left-0 right-0 h-1"
                style={{ backgroundColor: 'var(--koopa-green)' }}
              />
            )}
          </motion.button>
        </div>

        {/* Messages */}
        <AnimatePresence>
          {message && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="m-4 p-4 rounded-lg"
              style={{
                backgroundColor: message.type === 'success' 
                  ? 'rgba(20, 184, 166, 0.1)' 
                  : 'rgba(239, 68, 68, 0.1)',
                color: message.type === 'success' 
                  ? 'var(--koopa-green)' 
                  : '#ef4444',
                border: `1px solid ${message.type === 'success' ? 'var(--koopa-green)' : '#ef4444'}`,
              }}
            >
              {message.text}
            </motion.div>
          )}
        </AnimatePresence>

        {/* Content */}
        <div className="p-6 max-h-96 overflow-y-auto">
          <AnimatePresence mode="wait">
            {activeTab === 'upload' ? (
              <motion.div
                key="upload"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="space-y-6"
              >
                {/* Crop Name Input */}
                <div>
                  <label className="block text-sm font-medium mb-2" style={{ color: 'var(--beluga)' }}>
                    Crop Name
                  </label>
                  <input
                    type="text"
                    value={newCropName}
                    onChange={(e) => setNewCropName(e.target.value)}
                    placeholder="e.g., wheat, rice, corn..."
                    className="w-full px-4 py-2 rounded-lg outline-none text-sm"
                    style={{
                      backgroundColor: 'var(--black-lacquer)',
                      color: 'var(--beluga)',
                      border: '1px solid var(--black-lacquer)',
                    }}
                    disabled={isLoading}
                  />
                </div>

                {/* File Upload */}
                <div>
                  <label className="block text-sm font-medium mb-2" style={{ color: 'var(--beluga)' }}>
                    PDF Document
                  </label>
                  <motion.div
                    className="relative border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors"
                    style={{
                      borderColor: uploadFile ? 'var(--koopa-green)' : 'var(--black-lacquer)',
                      backgroundColor: uploadFile ? 'rgba(20, 184, 166, 0.05)' : 'transparent',
                    }}
                    whileHover={{ borderColor: 'var(--koopa-green)' }}
                    onClick={() => document.getElementById('file-input')?.click()}
                  >
                    <Upload className="w-8 h-8 mx-auto mb-2" style={{ color: 'var(--koopa-green)' }} />
                    <p style={{ color: 'var(--beluga)' }}>
                      {uploadFile ? uploadFile.name : 'Click to select PDF or drag and drop'}
                    </p>
                    <input
                      id="file-input"
                      type="file"
                      accept=".pdf"
                      onChange={handleFileChange}
                      className="hidden"
                      disabled={isLoading}
                    />
                  </motion.div>
                </div>

                {/* Upload Button */}
                <motion.button
                  onClick={handleUploadPDF}
                  disabled={!uploadFile || !newCropName.trim() || isLoading}
                  className="w-full py-3 rounded-lg font-medium flex items-center justify-center gap-2 relative overflow-hidden"
                  style={{
                    backgroundColor: 'var(--koopa-green)',
                    color: 'var(--whitent)',
                    opacity: !uploadFile || !newCropName.trim() || isLoading ? 0.5 : 1,
                  }}
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                >
                  {isLoading ? (
                    <>
                      <Loader className="w-4 h-4 animate-spin" />
                      Uploading...
                    </>
                  ) : (
                    <>
                      <Upload className="w-4 h-4" />
                      Upload PDF
                    </>
                  )}
                </motion.button>
              </motion.div>
            ) : (
              <motion.div
                key="manage"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="space-y-4"
              >
                {crops.length === 0 ? (
                  <div className="text-center py-8">
                    <p style={{ color: 'var(--zinc-dust)' }}>No crops uploaded yet</p>
                  </div>
                ) : (
                  crops.map((crop) => (
                    <motion.div
                      key={crop.name}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="p-4 rounded-lg relative overflow-hidden group"
                      style={{
                        backgroundColor: 'var(--black-lacquer)',
                        border: selectedCrop?.name === crop.name ? '2px solid var(--koopa-green)' : '1px solid var(--black-lacquer)',
                      }}
                    >
                      <motion.div
                        className="absolute inset-0 opacity-0 group-hover:opacity-10"
                        style={{ backgroundColor: 'var(--koopa-green)' }}
                      />

                      <div className="relative z-10">
                        <div className="flex justify-between items-start mb-3">
                          <div>
                            <h3 className="font-bold text-lg" style={{ color: 'var(--beluga)' }}>
                              {crop.name.charAt(0).toUpperCase() + crop.name.slice(1)}
                            </h3>
                            <div className="flex gap-4 mt-1 text-sm" style={{ color: 'var(--zinc-dust)' }}>
                              <span>📄 {crop.num_pdfs} PDF{crop.num_pdfs !== 1 ? 's' : ''}</span>
                              <span>📊 {crop.num_chunks} chunks</span>
                            </div>
                          </div>
                          <div className="flex gap-2">
                            <motion.button
                              onClick={() => handleRebuildIndex(crop.name)}
                              className="p-2 rounded-lg hover:opacity-80"
                              style={{ backgroundColor: 'var(--black-lacquer)' }}
                              whileHover={{ scale: 1.05 }}
                              disabled={isLoading}
                            >
                              <RefreshCw className="w-4 h-4" style={{ color: 'var(--koopa-green)' }} />
                            </motion.button>
                            <motion.button
                              onClick={() => handleDeleteCrop(crop.name)}
                              className="p-2 rounded-lg hover:opacity-80"
                              style={{ backgroundColor: 'rgba(239, 68, 68, 0.2)' }}
                              whileHover={{ scale: 1.05 }}
                              disabled={isLoading}
                            >
                              <Trash2 className="w-4 h-4" style={{ color: '#ef4444' }} />
                            </motion.button>
                          </div>
                        </div>

                        {/* Documents List */}
                        {crop.pdf_files.length > 0 && (
                          <div className="mt-3 pl-4 border-l" style={{ borderColor: 'var(--koopa-green)' }}>
                            {crop.pdf_files.map((pdf) => (
                              <div
                                key={pdf}
                                className="flex justify-between items-center py-1 text-sm"
                                style={{ color: 'var(--zinc-dust)' }}
                              >
                                <span>📜 {pdf}</span>
                                <motion.button
                                  onClick={() => handleDeleteDocument(crop.name, pdf)}
                                  className="p-1 rounded opacity-0 group-hover:opacity-100 transition-opacity"
                                  whileHover={{ scale: 1.1 }}
                                  disabled={isLoading}
                                >
                                  <X className="w-3 h-3" style={{ color: '#ef4444' }} />
                                </motion.button>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    </motion.div>
                  ))
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Footer */}
        <motion.div
          className="p-4 border-t text-center text-xs"
          style={{
            borderColor: 'var(--black-lacquer)',
            color: 'var(--zinc-dust)',
          }}
        >
          💡 Crop isolation is strict - searches use only the selected crop's documents
        </motion.div>
      </motion.div>
    </motion.div>
  );
}
