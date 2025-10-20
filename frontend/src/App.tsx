import { MantineProvider, Box } from '@mantine/core';
import { useState, useEffect } from 'react';
import { DoohSelector } from './components/DoohSelector';
import { CampaignCarousel } from './components/CampaignCarousel';
import '@mantine/core/styles.css';

function App() {
  const [selectedDoohId, setSelectedDoohId] = useState<number | null>(null);
  const [showMenu, setShowMenu] = useState(true);
  const [hideTimeout, setHideTimeout] = useState<NodeJS.Timeout | null>(null);

  // Hide menu after DOOH selection
  useEffect(() => {
    if (selectedDoohId !== null) {
      // Hide menu after 3 seconds when DOOH is selected
      const timeout = setTimeout(() => {
        setShowMenu(false);
      }, 3000);
      setHideTimeout(timeout);

      return () => {
        if (timeout) clearTimeout(timeout);
      };
    } else {
      // Always show menu when no DOOH selected
      setShowMenu(true);
    }
  }, [selectedDoohId]);

  // Show menu on mouse move
  const handleMouseMove = () => {
    if (selectedDoohId !== null) {
      setShowMenu(true);

      // Clear existing timeout
      if (hideTimeout) {
        clearTimeout(hideTimeout);
      }

      // Hide again after 3 seconds of inactivity
      const timeout = setTimeout(() => {
        setShowMenu(false);
      }, 3000);
      setHideTimeout(timeout);
    }
  };

  return (
    <MantineProvider>
      <Box
        onMouseMove={handleMouseMove}
        style={{
          position: 'relative',
          width: '100vw',
          height: '100vh',
          backgroundColor: '#000',
          overflow: 'hidden',
          cursor: showMenu ? 'default' : 'none',
        }}
      >
        {/* DOOH Selector - Fixed overlay at top with slide animation */}
        <Box
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            padding: '20px',
            backgroundColor: 'rgba(0, 0, 0, 0.8)',
            backdropFilter: 'blur(10px)',
            zIndex: 2000,
            borderBottom: '1px solid rgba(255, 255, 255, 0.1)',
            transform: showMenu ? 'translateY(0)' : 'translateY(-100%)',
            transition: 'transform 0.3s ease-in-out',
          }}
        >
          <Box style={{ maxWidth: '500px', margin: '0 auto' }}>
            <DoohSelector
              selectedDoohId={selectedDoohId}
              onDoohSelect={setSelectedDoohId}
            />
          </Box>
        </Box>

        {/* Campaign Carousel - Fullscreen */}
        {selectedDoohId && <CampaignCarousel doohId={selectedDoohId} />}

        {/* Placeholder when no DOOH selected */}
        {!selectedDoohId && (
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
              color: 'rgba(255, 255, 255, 0.3)',
              fontSize: '24px',
              fontWeight: 300,
              paddingTop: '100px',
            }}
          >
            Select a DOOH display to start
          </Box>
        )}
      </Box>
    </MantineProvider>
  );
}

export default App;
