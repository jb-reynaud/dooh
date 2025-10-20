import { Box } from '@mantine/core';
import { useState, useEffect } from 'react';
import { DoohSelector } from '../components/DoohSelector';
import { CampaignCarousel } from '../components/CampaignCarousel';

export function Display() {
  const [selectedDoohId, setSelectedDoohId] = useState<number | null>(null);
  const [showMenu, setShowMenu] = useState(true);
  const [hideTimeout, setHideTimeout] = useState<NodeJS.Timeout | null>(null);

  useEffect(() => {
    if (selectedDoohId !== null) {
      const timeout = setTimeout(() => {
        setShowMenu(false);
      }, 3000);
      setHideTimeout(timeout);

      return () => {
        if (timeout) clearTimeout(timeout);
      };
    } else {
      setShowMenu(true);
    }
  }, [selectedDoohId]);

  const handleMouseMove = () => {
    if (selectedDoohId !== null) {
      setShowMenu(true);

      if (hideTimeout) {
        clearTimeout(hideTimeout);
      }

      const timeout = setTimeout(() => {
        setShowMenu(false);
      }, 3000);
      setHideTimeout(timeout);
    }
  };

  return (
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

      {selectedDoohId && <CampaignCarousel doohId={selectedDoohId} />}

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
  );
}
