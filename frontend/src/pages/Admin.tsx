import { useNavigate } from 'react-router-dom';
import { Container, Title, Text, Button, Paper, Group } from '@mantine/core';
import { authService } from '../services/auth';

export function Admin() {
  const navigate = useNavigate();
  const user = authService.getUser();

  const handleLogout = async () => {
    await authService.logout();
    navigate('/login');
  };

  return (
    <Container size="md" my={40}>
      <Paper withBorder shadow="md" p={30} radius="md">
        <Group justify="space-between" mb="xl">
          <div>
            <Title order={2}>Admin Dashboard</Title>
            <Text size="sm" c="dimmed" mt={5}>
              Welcome, {user?.pseudo}
            </Text>
          </div>
          <Button variant="outline" onClick={handleLogout}>
            Logout
          </Button>
        </Group>

        <div>
          <Title order={3} mb="md">User Information</Title>
          <Text><strong>Email:</strong> {user?.email}</Text>
          <Text><strong>Role:</strong> {user?.role}</Text>
          <Text><strong>ID:</strong> {user?.id}</Text>
        </div>

        <Paper withBorder p="md" mt="xl" bg="gray.0">
          <Title order={4} mb="sm">Admin Features</Title>
          <Text size="sm" c="dimmed">
            This is a placeholder admin dashboard. You can add management features here:
          </Text>
          <ul>
            <li>Manage Users</li>
            <li>Manage DOOH Displays</li>
            <li>Manage Campaigns</li>
            <li>View Analytics</li>
          </ul>
        </Paper>
      </Paper>
    </Container>
  );
}
