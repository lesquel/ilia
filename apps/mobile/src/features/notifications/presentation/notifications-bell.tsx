import { Bell } from 'lucide-react-native';
import { useRouter } from 'expo-router';
import { useState } from 'react';
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from 'react-native';

import { useTheme } from '@/core/theme';
import { DropdownMenu } from '@/core/ui/dropdown-menu';
import { Icon } from '@/core/ui/icon';
import { CODE_MODULE_APP_HREF } from '@/features/catalog/domain/course-category';
import {
  useMarkAllNotificationsRead,
  useMarkNotificationRead,
  useNotifications,
} from '@/features/notifications/application/use-notifications';

/**
 * Campana compacta en la barra superior: avisos recientes y contador de no leídos.
 */
export function NotificationsBell() {
  const theme = useTheme();
  const router = useRouter();
  const { notifications, unreadCount, isLoading } = useNotifications();
  const markRead = useMarkNotificationRead();
  const markAll = useMarkAllNotificationsRead();
  const [open, setOpen] = useState(false);

  const close = () => setOpen(false);
  const recent = notifications.slice(0, 8);

  return (
    <DropdownMenu
      isOpen={open}
      onClose={close}
      trigger={
        <Pressable
          accessibilityRole="button"
          accessibilityLabel={
            unreadCount > 0
              ? `Notificaciones, ${unreadCount} sin leer`
              : 'Notificaciones'
          }
          accessibilityState={{ expanded: open }}
          onPress={() => setOpen((value) => !value)}
          style={({ pressed }) => [
            styles.trigger,
            {
              borderColor: theme.colors.divider,
              backgroundColor: theme.colors.neutral[100],
              opacity: pressed ? 0.75 : 1,
            },
          ]}
        >
          <Icon glyph={Bell} size={18} color={theme.colors.text} />
          {unreadCount > 0 ? (
            <View style={[styles.badge, { backgroundColor: theme.colors.accentButton }]}>
              <Text style={styles.badgeText}>{unreadCount > 9 ? '9+' : unreadCount}</Text>
            </View>
          ) : null}
        </Pressable>
      }
    >
      <View style={styles.menuHead}>
        <Text style={[styles.menuTitle, { color: theme.colors.text }]}>Notificaciones</Text>
        {unreadCount > 0 ? (
          <Pressable
            accessibilityRole="button"
            disabled={markAll.isPending}
            onPress={() => {
              markAll.mutate();
            }}
          >
            <Text style={[styles.markAll, { color: theme.colors.accentAlt }]}>
              Marcar todas como leídas
            </Text>
          </Pressable>
        ) : null}
      </View>

      {isLoading ? (
        <View style={styles.loading}>
          <ActivityIndicator color={theme.colors.accent} />
        </View>
      ) : null}

      {!isLoading && recent.length === 0 ? (
        <Text style={[styles.empty, { color: theme.colors.neutral[600] }]}>
          No tienes avisos por ahora.
        </Text>
      ) : null}

      {recent.map((item) => {
        const unread = item.readAt === null;
        return (
          <Pressable
            key={item.id}
            accessibilityRole="button"
            onPress={() => {
              if (unread) markRead.mutate(item.id);
              const source = item.payload?.source;
              const kind = item.payload?.kind;
              if (source === 'code_module' || kind === 'grade_revise' || kind === 'grade_approved') {
                close();
                router.push(CODE_MODULE_APP_HREF);
              }
            }}
            style={({ pressed }) => [
              styles.item,
              {
                backgroundColor: unread ? theme.colors.neutral[100] : 'transparent',
                opacity: pressed ? 0.8 : 1,
              },
            ]}
          >
            <Text style={[styles.itemTitle, { color: theme.colors.text }]} numberOfLines={2}>
              {item.title}
            </Text>
            {item.body ? (
              <Text style={[styles.itemBody, { color: theme.colors.neutral[600] }]} numberOfLines={2}>
                {item.body}
              </Text>
            ) : null}
          </Pressable>
        );
      })}
    </DropdownMenu>
  );
}

const styles = StyleSheet.create({
  trigger: {
    width: 36,
    height: 36,
    borderWidth: 1,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
  },
  badge: {
    position: 'absolute',
    top: -4,
    right: -4,
    minWidth: 16,
    height: 16,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 4,
  },
  badgeText: {
    color: '#ffffff',
    fontSize: 10,
    fontWeight: '700',
  },
  menuHead: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 8,
    paddingHorizontal: 14,
    paddingVertical: 10,
  },
  menuTitle: {
    fontSize: 15,
    fontWeight: '700',
  },
  markAll: {
    fontSize: 12,
    fontWeight: '600',
  },
  loading: {
    paddingVertical: 16,
    alignItems: 'center',
  },
  empty: {
    fontSize: 13,
    paddingHorizontal: 14,
    paddingBottom: 12,
  },
  item: {
    paddingHorizontal: 14,
    paddingVertical: 10,
    gap: 2,
  },
  itemTitle: {
    fontSize: 14,
    fontWeight: '600',
  },
  itemBody: {
    fontSize: 12,
    lineHeight: 17,
  },
});