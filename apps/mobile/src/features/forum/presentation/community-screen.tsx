import { Link } from 'expo-router';
import { ArrowUpRight, ChevronRight, MessagesSquare } from 'lucide-react-native';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import { useTheme } from '@/core/theme';
import { Icon } from '@/core/ui/icon';
import { EmptyState, ErrorState } from '@/core/ui/state-view';
import { Card, ScreenHeader, SectionHeading } from '@/core/ui/surface';
import { useSession } from '@/features/auth';
import { useCommunity } from '@/features/forum/application/use-forum';
import { CommunityScreenSkeleton } from '@/features/forum/presentation/community-screen-skeleton';

export function CommunityScreen() {
  const theme = useTheme();
  const { user } = useSession();
  const { courses, isLoading, error, refetch } = useCommunity();
  return (
    <ScrollView style={{ backgroundColor: theme.colors.bg }} contentContainerStyle={styles.content}>
      <ScreenHeader title="Comunidad" subtitle="Las conversaciones de tus cursos, en un solo lugar." actions={user ? (
        <Link href={`/community/members/${user.id}`} asChild>
          <Pressable accessibilityRole="link" style={StyleSheet.flatten([styles.profileLink, { borderColor: theme.colors.divider, backgroundColor: theme.colors.surface }])}>
            <Text style={[styles.profileText, { color: theme.colors.accentAlt }]}>Mi actividad</Text>
            <Icon glyph={ArrowUpRight} size={17} color={theme.colors.accentAlt} />
          </Pressable>
        </Link>
      ) : undefined} />
      {isLoading ? <CommunityScreenSkeleton /> : error ? <ErrorState error={error} onRetry={() => void refetch()} /> : courses.length === 0 ? (
        <EmptyState glyph={MessagesSquare} title="Aún no tienes foros disponibles" hint="Cuando te inscribas en un curso, su foro aparecerá aquí." action={{ label: 'Explorar cursos', href: '/catalog' }} />
      ) : (
        <View style={styles.section}>
          <SectionHeading title="Foros de tus cursos" hint={`${courses.length} ${courses.length === 1 ? 'curso' : 'cursos'}`} />
          <View style={styles.list}>
            {courses.map((course) => (
              <Card key={course.slug} style={styles.course}>
                <View style={styles.courseHeading}>
                  <View style={[styles.icon, { backgroundColor: theme.colors.accentRamp[100] }]}><Icon glyph={MessagesSquare} size={21} color={theme.colors.accentAlt} /></View>
                  <View style={styles.copy}>
                    <Text style={[styles.title, { color: theme.colors.text }]}>{course.title}</Text>
                    {course.summary ? <Text style={[styles.summary, { color: theme.colors.neutral[600] }]} numberOfLines={2}>{course.summary}</Text> : null}
                  </View>
                </View>
                <View style={styles.modules}>
                  {course.modules.length ? course.modules.map((module) => (
                    module.forums.map((forum) => {
                        const cohortQuery = forum.cohortId
                          ? `&cohortId=${forum.cohortId}&cohortTitle=${encodeURIComponent(forum.cohortTitle ?? '')}`
                          : '';
                        return (
                          <Link key={`${module.id}-${forum.cohortId ?? 'general'}`} href={`/catalog/${course.slug}/forum?moduleId=${module.id}${cohortQuery}`} asChild>
                            <Pressable accessibilityRole="link" accessibilityLabel={`Abrir foro de ${module.title}${forum.cohortTitle ? `, cohorte ${forum.cohortTitle}` : ''}`} style={({ pressed }) => StyleSheet.flatten([styles.module, { borderColor: theme.colors.divider, backgroundColor: pressed ? theme.colors.accentRamp[100] : theme.colors.surface }])}>
                              <View style={styles.moduleCopy}>
                                <Text style={[styles.moduleTitle, { color: theme.colors.text }]}>{module.title}</Text>
                                <Text style={[styles.moduleLabel, { color: theme.colors.neutral[600] }]}>{forum.cohortTitle ? `Cohorte · ${forum.cohortTitle}` : 'Foro general'}</Text>
                              </View>
                              <Icon glyph={ChevronRight} size={19} color={theme.colors.accentAlt} />
                            </Pressable>
                          </Link>
                        );
                      })
                  )) : <Text style={[styles.summary, { color: theme.colors.neutral[600] }]}>Este curso todavía no tiene módulos publicados.</Text>}
                </View>
              </Card>
            ))}
          </View>
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  content: { width: '100%', maxWidth: 1040, alignSelf: 'center', padding: 24, paddingBottom: 64, gap: 30 },
  profileLink: { minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 16, borderWidth: 1, borderRadius: 12, alignSelf: 'flex-start' },
  profileText: { fontSize: 14, fontWeight: '600' },
  section: { gap: 16 },
  list: { gap: 16 },
  course: { gap: 24, padding: 24 },
  courseHeading: { flexDirection: 'row', alignItems: 'flex-start', gap: 16 },
  modules: { gap: 8 },
  module: { minHeight: 68, borderWidth: 1, borderRadius: 12, paddingHorizontal: 16, paddingVertical: 12, flexDirection: 'row', alignItems: 'center', gap: 12 },
  moduleCopy: { flex: 1, gap: 4 },
  moduleTitle: { fontSize: 15, fontWeight: '600' },
  moduleLabel: { fontSize: 13 },
  icon: { width: 44, height: 44, borderRadius: 12, alignItems: 'center', justifyContent: 'center' },
  copy: { flex: 1, gap: 5 },
  title: { fontSize: 19, fontWeight: '700' },
  summary: { fontSize: 14, lineHeight: 21 },
});
