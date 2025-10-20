import { Box, Loader, Text } from '@mantine/core';
import { useEffect, useState } from 'react';
import { fetchDoohCampaigns } from '../services/api';
import type { Campaign } from '../types/api';
import { CircularTimer } from './CircularTimer';

interface CampaignCarouselProps {
  doohId: number;
}

export function CampaignCarousel({ doohId }: CampaignCarouselProps) {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [previousIndex, setPreviousIndex] = useState<number | null>(null);
  const [remainingTime, setRemainingTime] = useState(0);
  const [isTransitioning, setIsTransitioning] = useState(false);

  // Load campaigns when doohId changes
  useEffect(() => {
    const loadCampaigns = async () => {
      try {
        setLoading(true);
        setCurrentIndex(0);
        setPreviousIndex(null);
        const data = await fetchDoohCampaigns(doohId);
        setCampaigns(data);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load campaigns');
        setCampaigns([]);
      } finally {
        setLoading(false);
      }
    };

    loadCampaigns();
  }, [doohId]);

  // Initialize remaining time when campaigns or currentIndex changes
  useEffect(() => {
    if (campaigns.length === 0) return;
    const currentCampaign = campaigns[currentIndex];
    setRemainingTime(currentCampaign.duration);

    // Clean up previous image after transition completes
    if (isTransitioning) {
      const cleanup = setTimeout(() => {
        setPreviousIndex(null);
        setIsTransitioning(false);
      }, 800); // Match animation duration
      return () => clearTimeout(cleanup);
    }
  }, [campaigns, currentIndex, isTransitioning]);

  // Preload next image
  useEffect(() => {
    if (campaigns.length === 0) return;

    const nextIndex = (currentIndex + 1) % campaigns.length;
    const nextImage = new Image();
    nextImage.src = campaigns[nextIndex].asset_url;
  }, [campaigns, currentIndex]);

  // Countdown timer (1 second interval)
  useEffect(() => {
    if (campaigns.length === 0 || remainingTime <= 0) return;

    const timer = setInterval(() => {
      setRemainingTime((prev) => {
        if (prev <= 1) {
          // Save current as previous
          setPreviousIndex(currentIndex);
          // Start transition animation
          setIsTransitioning(true);
          // Change to next image
          setCurrentIndex((idx) => (idx + 1) % campaigns.length);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [campaigns, remainingTime, currentIndex]);

  if (loading) {
    return (
      <Box
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          width: '100vw',
          height: '100vh',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: '#000',
        }}
      >
        <Loader size="xl" color="white" />
      </Box>
    );
  }

  if (error) {
    return (
      <Box
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          width: '100vw',
          height: '100vh',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: '#000',
        }}
      >
        <Text c="red" size="xl">
          {error}
        </Text>
      </Box>
    );
  }

  if (campaigns.length === 0) {
    return (
      <Box
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          width: '100vw',
          height: '100vh',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: '#000',
        }}
      >
        <Text c="dimmed" size="xl">
          No campaigns found for this DOOH display
        </Text>
      </Box>
    );
  }

  const currentCampaign = campaigns[currentIndex];
  const previousCampaign = previousIndex !== null ? campaigns[previousIndex] : null;

  return (
    <>
      {/* Fullscreen container */}
      <Box
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          width: '100vw',
          height: '100vh',
          overflow: 'hidden',
          backgroundColor: '#000',
        }}
      >
        {/* Previous image sliding out (if transitioning) */}
        {previousCampaign && isTransitioning && (
          <Box
            key={`previous-${previousCampaign.id}`}
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              height: '100%',
              animation: 'slideOutUp 0.8s ease-in-out forwards',
              zIndex: 1,
            }}
          >
            <img
              src={previousCampaign.asset_url}
              alt={`Campaign ${previousCampaign.id}`}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
              }}
            />
          </Box>
        )}

        {/* Current image sliding in */}
        <Box
          key={`current-${currentCampaign.id}`}
          style={{
            position: 'absolute',
            top: 0,
            left: 0,
            width: '100%',
            height: '100%',
            animation: isTransitioning ? 'slideInDown 0.8s ease-in-out' : 'none',
            zIndex: 2,
          }}
        >
          <img
            src={currentCampaign.asset_url}
            alt={`Campaign ${currentCampaign.id}`}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              animation: `kenBurnsZoom ${currentCampaign.duration}s ease-out`,
            }}
          />
        </Box>
      </Box>

      {/* Circular timer in bottom right */}
      <CircularTimer duration={currentCampaign.duration} remaining={remainingTime} />

      {/* CSS Animations */}
      <style>{`
        @keyframes slideInDown {
          from {
            transform: translateY(100%);
          }
          to {
            transform: translateY(0);
          }
        }

        @keyframes slideOutUp {
          from {
            transform: translateY(0);
          }
          to {
            transform: translateY(-100%);
          }
        }

        @keyframes kenBurnsZoom {
          0% {
            transform: scale(1);
          }
          100% {
            transform: scale(1.1);
          }
        }
      `}</style>
    </>
  );
}
