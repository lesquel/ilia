import { HttpClient, httpClient } from '@/core/api/http-client';
import type {
  AppNotification,
  SyncAchievementsResult,
} from '@/features/notifications/domain/entities';

interface NotificationDto {
  id: string;
  kind: string;
  title: string;
  body: string;
  payload: Record<string, unknown>;
  read_at: string | null;
  created_at: string | null;
}

function mapNotification(dto: NotificationDto): AppNotification {
  return {
    id: dto.id,
    kind: dto.kind as AppNotification['kind'],
    title: dto.title,
    body: dto.body,
    payload: dto.payload,
    readAt: dto.read_at,
    createdAt: dto.created_at,
  };
}

export interface NotificationsRepository {
  list(unreadOnly?: boolean): Promise<{ items: AppNotification[]; unreadCount: number }>;
  markRead(notificationId: string): Promise<void>;
  markAllRead(): Promise<void>;
  syncAchievements(progress: {
    completedLessons: number;
    passedActivities: number;
    finishedCourses: number;
  }): Promise<SyncAchievementsResult>;
}

export class HttpNotificationsRepository implements NotificationsRepository {
  constructor(private readonly http: HttpClient = httpClient) {}

  async list(unreadOnly = false): Promise<{ items: AppNotification[]; unreadCount: number }> {
    const dto = await this.http.get<{ items: NotificationDto[]; unread_count: number }>(
      `/notifications${unreadOnly ? '?unread_only=true' : ''}`,
    );
    return {
      items: dto.items.map(mapNotification),
      unreadCount: dto.unread_count,
    };
  }

  async markRead(notificationId: string): Promise<void> {
    await this.http.post(`/notifications/${encodeURIComponent(notificationId)}/read`, {});
  }

  async markAllRead(): Promise<void> {
    await this.http.post('/notifications/read-all', {});
  }

  async syncAchievements(progress: {
    completedLessons: number;
    passedActivities: number;
    finishedCourses: number;
  }): Promise<SyncAchievementsResult> {
    const dto = await this.http.post<{
      achievements: string[];
      newly_unlocked: string[];
      notifications_created: number;
    }>('/achievements/sync', {
      completed_lessons: progress.completedLessons,
      passed_activities: progress.passedActivities,
      finished_courses: progress.finishedCourses,
    });
    return {
      achievements: dto.achievements,
      newlyUnlocked: dto.newly_unlocked,
      notificationsCreated: dto.notifications_created,
    };
  }
}

export const notificationsRepository = new HttpNotificationsRepository();