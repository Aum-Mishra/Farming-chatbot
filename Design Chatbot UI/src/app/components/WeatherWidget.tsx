import { motion, AnimatePresence } from 'motion/react';
import { useState, useEffect } from 'react';
import { Cloud, Droplets, Wind, AlertTriangle, AlertCircle, Info, ChevronDown } from 'lucide-react';

interface WeatherFlag {
  level: 'info' | 'warning' | 'alert';
  icon: string;
  message: string;
  action: string;
  tag: string;
}

interface DayForecast {
  date: string;
  temp_min: number;
  temp_max: number;
  temp_avg: number;
  humidity_avg: number;
  rain_total_mm: number;
  pop_max: number;
  wind_avg: number;
  wind_max: number;
  icon: string;
  description: string;
}

interface WeatherData {
  status: string;
  location?: any;
  forecast?: {
    days: DayForecast[];
    overall: any;
  };
  flags?: WeatherFlag[];
  current?: any;
}

interface WeatherWidgetProps {
  lat?: number;
  lon?: number;
  crop?: string | null;
}

const getWeatherEmoji = (icon: string): string => {
  const iconMap: { [key: string]: string } = {
    '01d': '☀️', '01n': '🌙',
    '02d': '⛅', '02n': '☁️',
    '03d': '☁️', '03n': '☁️',
    '04d': '☁️', '04n': '☁️',
    '09d': '🌧️', '09n': '🌧️',
    '10d': '🌧️', '10n': '🌧️',
    '11d': '⛈️', '11n': '⛈️',
    '13d': '❄️', '13n': '❄️',
    '50d': '🌫️', '50n': '🌫️',
  };
  return iconMap[icon] || '🌤️';
};

const getLevelIcon = (level: string) => {
  switch (level) {
    case 'alert':
      return <AlertTriangle className="w-4 h-4 text-red-500" />;
    case 'warning':
      return <AlertCircle className="w-4 h-4 text-yellow-500" />;
    case 'info':
      return <Info className="w-4 h-4 text-blue-500" />;
    default:
      return null;
  }
};

const getLevelColor = (level: string): string => {
  switch (level) {
    case 'alert':
      return 'bg-red-500/20 border-red-500/50';
    case 'warning':
      return 'bg-yellow-500/20 border-yellow-500/50';
    case 'info':
      return 'bg-blue-500/20 border-blue-500/50';
    default:
      return 'bg-gray-500/20 border-gray-500/50';
  }
};

export function WeatherWidget({ lat = 28.7041, lon = 77.1025, crop }: WeatherWidgetProps) {
  const [weatherData, setWeatherData] = useState<WeatherData | null>(null);
  const [isExpanded, setIsExpanded] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Default to Delhi if not provided
  const latitude = lat || 28.7041;
  const longitude = lon || 77.1025;

  const fetchWeather = async () => {
    try {
      setIsLoading(true);
      setError(null);
      
      const response = await fetch('http://localhost:8000/api/weather/forecast', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          lat: latitude,
          lon: longitude,
          crop: crop || undefined,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to fetch weather');
      }

      const data = await response.json();
      setWeatherData(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load weather');
      console.error('Weather fetch error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  // Fetch weather on mount and when location/crop changes
  useEffect(() => {
    fetchWeather();
    // Refresh every 30 minutes
    const interval = setInterval(fetchWeather, 30 * 60 * 1000);
    return () => clearInterval(interval);
  }, [latitude, longitude, crop]);

  if (!weatherData || weatherData.status === 'error') {
    return (
      <motion.div
        className="px-3 py-2 border-b relative z-10"
        style={{ borderColor: 'var(--black-lacquer)' }}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
      >
        <button
          onClick={fetchWeather}
          className="w-full flex items-center gap-2 px-2 py-2 rounded text-xs hover:bg-gray-800 transition-colors"
          style={{ color: 'var(--zinc-dust)' }}
        >
          <Cloud className="w-4 h-4" />
          <span>Weather unavailable</span>
        </button>
      </motion.div>
    );
  }

  const overall = weatherData.forecast?.overall;
  const days = weatherData.forecast?.days || [];
  const flags = weatherData.flags || [];

  const todayForecast = days[0];
  const highestAlert = flags.find(f => f.level === 'alert');
  const hasWarning = flags.some(f => f.level === 'warning');

  return (
    <motion.div
      className="px-3 py-2 border-b relative z-10"
      style={{ borderColor: 'var(--black-lacquer)' }}
      initial={{ opacity: 0, height: 0 }}
      animate={{ opacity: 1, height: 'auto' }}
      transition={{ duration: 0.3 }}
    >
      {/* Collapsed Header */}
      <motion.button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full flex items-center gap-2 px-2 py-2 rounded hover:bg-gray-800/50 transition-all group"
        style={{ color: 'var(--zinc-dust)' }}
      >
        <div className="flex items-center gap-2 flex-1">
          <Cloud className="w-4 h-4" />
          <div className="text-left flex-1">
            <p className="text-xs font-medium" style={{ color: 'var(--beluga)' }}>
              {todayForecast
                ? `${todayForecast.temp_min}°-${todayForecast.temp_max}°C ${getWeatherEmoji(todayForecast.icon)}`
                : 'Weather'}
            </p>
          </div>
        </div>
        {(highestAlert || hasWarning) && (
          <motion.div
            animate={{ scale: [1, 1.2, 1] }}
            transition={{ duration: 2, repeat: Infinity }}
          >
            {highestAlert ? (
              <AlertTriangle className="w-4 h-4 text-red-500" />
            ) : (
              <AlertCircle className="w-4 h-4 text-yellow-500" />
            )}
          </motion.div>
        )}
        <motion.div
          rotate={isExpanded ? 180 : 0}
          transition={{ duration: 0.3 }}
        >
          <ChevronDown className="w-4 h-4" />
        </motion.div>
      </motion.button>

      {/* Expanded Content */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3 }}
            className="overflow-hidden"
          >
            <div className="mt-2 space-y-2 text-xs">
              {/* Today's Overview */}
              {todayForecast && (
                <motion.div
                  className="p-2 rounded"
                  style={{ backgroundColor: 'var(--black-lacquer)' }}
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.1 }}
                >
                  <p style={{ color: 'var(--zinc-dust)' }}>Today</p>
                  <div className="grid grid-cols-2 gap-1 mt-1">
                    <div className="flex items-center gap-1">
                      <span>🌡️</span>
                      <span style={{ color: 'var(--beluga)' }}>
                        {todayForecast.temp_min}° - {todayForecast.temp_max}°C
                      </span>
                    </div>
                    <div className="flex items-center gap-1">
                      <Droplets className="w-3 h-3" style={{ color: 'var(--koopa-green)' }} />
                      <span style={{ color: 'var(--beluga)' }}>
                        {todayForecast.humidity_avg}%
                      </span>
                    </div>
                    <div className="flex items-center gap-1">
                      <Wind className="w-3 h-3" style={{ color: 'var(--koopa-green)' }} />
                      <span style={{ color: 'var(--beluga)' }}>
                        {todayForecast.wind_avg} m/s
                      </span>
                    </div>
                    <div className="flex items-center gap-1">
                      <span>💧</span>
                      <span style={{ color: 'var(--beluga)' }}>
                        {todayForecast.rain_total_mm}mm
                      </span>
                    </div>
                  </div>
                </motion.div>
              )}

              {/* 5-Day Forecast Summary */}
              {overall && (
                <motion.div
                  className="p-2 rounded"
                  style={{ backgroundColor: 'var(--black-lacquer)' }}
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.2 }}
                >
                  <p style={{ color: 'var(--zinc-dust)' }}>5-Day Overview</p>
                  <div className="grid grid-cols-2 gap-1 mt-1 text-xs">
                    <div>
                      <p style={{ color: 'var(--zinc-dust)' }}>Temp</p>
                      <p style={{ color: 'var(--beluga)' }}>
                        {overall.temp_min}° - {overall.temp_max}°C
                      </p>
                    </div>
                    <div>
                      <p style={{ color: 'var(--zinc-dust)' }}>Rain</p>
                      <p style={{ color: 'var(--beluga)' }}>
                        {overall.rainy_days} rainy days
                      </p>
                    </div>
                  </div>
                </motion.div>
              )}

              {/* Agricultural Alerts */}
              {flags.length > 0 && (
                <motion.div
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.3 }}
                  className="space-y-1"
                >
                  <p style={{ color: 'var(--zinc-dust)' }} className="px-2">
                    Farm Alerts
                  </p>
                  {flags.slice(0, 3).map((flag, idx) => (
                    <motion.div
                      key={flag.tag}
                      className={`p-2 rounded border ${getLevelColor(flag.level)}`}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.3 + idx * 0.1 }}
                    >
                      <div className="flex items-start gap-2">
                        <span className="text-lg">{flag.icon}</span>
                        <div className="flex-1">
                          <p style={{ color: 'var(--beluga)' }} className="font-medium">
                            {flag.message}
                          </p>
                          <p style={{ color: 'var(--zinc-dust)' }} className="mt-1">
                            {flag.action}
                          </p>
                        </div>
                      </div>
                    </motion.div>
                  ))}
                </motion.div>
              )}

              {/* Refresh Button */}
              <motion.button
                onClick={fetchWeather}
                disabled={isLoading}
                className="w-full px-2 py-1 rounded text-xs font-medium transition-colors disabled:opacity-50"
                style={{
                  backgroundColor: 'var(--koopa-green)',
                  color: 'var(--whitent)',
                }}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                {isLoading ? 'Updating...' : 'Refresh Weather'}
              </motion.button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
