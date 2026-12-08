import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  notificationsRepository,
  type NotificationsRepository,
} from '@/features/notifications/data/notifications-repository';
import type { SyncAchievementsResult } from '@/features/notifications/domain/entities';

export const notificationKeys = {
  list: ['notifications', 'list'] as const,
};

export function useNotifications(repository: NotificationsRepository = notificationsRepository) {
  const query = useQuery({
    queryKey: notificationKeys.list,
    queryFn: () => repository.list(),
    staleTime: 60_000,
  });

  return {
    notifications: query.data?.items ?? [],
    unreadCount: query.data?.unreadCount ?? 0,
    isLoading: query.isLoading,
    error: query.error,
    refetch: query.refetch,
  };
}

export function useMarkNotificationRead(
  repository: NotificationsRepository = notificationsRepository,
) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (notificationId: string) => repository.markRead(notificationId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: notificationKeys.list });
    },
  });
}

export function useMarkAllNotificationsRead(
  repository: NotificationsRepository = notificationsRepository,
) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => repository.markAllRead(),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: notificationKeys.list });
    },
  });
}

export function useSyncAchievements(
  repository: NotificationsRepository = notificationsRepository,
) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (progress: {
      completedLessons: number;
      passedActivities: number;
      finishedCourses: number;
    }) => repository.syncAchievements(progress),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: notificationKeys.list });
    },
  });
}

export function achievementUnlockBanner(
  result: SyncAchievementsResult | undefined,
): string | null {
  if (!result || result.newlyUnlocked.length === 0) return null;
  if (result.newlyUnlocked.length === 1) {
    return '¡Desbloqueaste un logro nuevo! Revisa tus credenciales.';
  }
  return `¡Desbloqueaste ${result.newlyUnlocked.length} logros nuevos!`;
}