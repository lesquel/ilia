export type NotificationKind = 'achievement_unlocked' | 'system' | 'billing';

export interface AppNotification {
  id: string;
  kind: NotificationKind;
  title: string;
  body: string;
  payload: Record<string, unknown>;
  readAt: string | null;
  createdAt: string | null;
}

export interface SyncAchievementsResult {
  achievements: string[];
  newlyUnlocked: string[];
  notificationsCreated: number;
}