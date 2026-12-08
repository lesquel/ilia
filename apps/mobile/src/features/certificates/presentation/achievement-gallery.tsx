import {
  BookOpenCheck,
  Flag,
  FlaskConical,
  Medal,
  Route,
  Star,
  Trophy,
} from 'lucide-react-native';
import { StyleSheet, Text, View } from 'react-native';

import { useTheme } from '@/core/theme';
import { Icon } from '@/core/ui/icon';
import { deriveAchievements, type AchievementSource } from '@/features/certificates/domain/achievements';

const GLYPHS = [Flag, BookOpenCheck, Star, FlaskConical, Medal, Trophy, Route] as const;

export function AchievementGallery({ courses }: { courses: readonly AchievementSource[] }) {
  const theme = useTheme();
  const achievements = deriveAchievements(courses);
  const earnedCount = achievements.filter((item) => item.earned).length;

  return (
    <View style={styles.section}>
      <View style={styles.heading}>
        <View style={styles.headingCopy}>
          <Text accessibilityRole="header" style={[styles.title, { color: theme.colors.text }]}>Credenciales de logro</Text>
          <Text style={[styles.subtitle, { color: theme.colors.neutral[600] }]}>Cada una se desbloquea con tu avance guardado en ILIA.</Text>
        </View>
        <Text style={[styles.count, { color: theme.colors.accentAlt }]}>{earnedCount} de {achievements.length} conseguidas</Text>
      </View>
      <View style={styles.grid}>
        {achievements.map((achievement, index) => (
          <View
            key={achievement.id}
            accessibilityLabel={`${achievement.title}: ${achievement.earned ? 'Conseguida' : `${achievement.progress} de ${achievement.goal}`}. ${achievement.criterion}`}
            style={[styles.card, { backgroundColor: theme.colors.surface, borderColor: achievement.earned ? theme.colors.accentRamp[300] : theme.colors.divider }]}
          >
            <View style={[styles.medallion, { backgroundColor: achievement.earned ? theme.colors.accentRamp[100] : theme.colors.neutral[100], borderColor: achievement.earned ? theme.colors.accentRamp[300] : theme.colors.neutral[300] }]}>
              <View style={[styles.medallionInner, { borderColor: achievement.earned ? theme.colors.accentAlt : theme.colors.neutral[400] }]}>
                <Icon glyph={GLYPHS[index]} size={27} color={achievement.earned ? theme.colors.accentAlt : theme.colors.neutral[500]} />
              </View>
            </View>
            <View style={styles.cardCopy}>
              <Text style={[styles.cardTitle, { color: theme.colors.text }]}>{achievement.title}</Text>
              <Text style={[styles.criterion, { color: theme.colors.neutral[600] }]}>{achievement.criterion}</Text>
              <Text style={[styles.status, { color: achievement.earned ? theme.colors.accentAlt : theme.colors.neutral[600] }]}>
                {achievement.earned ? 'CONSEGUIDA' : `${achievement.progress} / ${achievement.goal}`}
              </Text>
              <View style={[styles.track, { backgroundColor: theme.colors.neutral[200] }]}>
                <View style={[styles.fill, { width: `${(achievement.progress / achievement.goal) * 100}%`, backgroundColor: theme.colors.accent }]} />
              </View>
            </View>
          </View>
        ))}
      </View>
      <Text style={[styles.note, { color: theme.colors.neutral[600] }]}>Estas credenciales muestran avances dentro de ILIA. El certificado de curso es el que tiene verificación pública.</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  section: { gap: 16, marginTop: 18 },
  heading: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'flex-end', justifyContent: 'space-between', gap: 12 },
  headingCopy: { gap: 4, flex: 1, minWidth: 230 },
  title: { fontSize: 22, fontWeight: '700' },
  subtitle: { fontSize: 14, lineHeight: 21 },
  count: { fontSize: 13, fontWeight: '700' },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: 12 },
  card: { flexGrow: 1, flexBasis: 330, minWidth: 245, flexDirection: 'row', alignItems: 'center', gap: 18, borderWidth: 1, borderRadius: 14, padding: 18 },
  medallion: { width: 76, height: 76, borderRadius: 38, borderWidth: 1, alignItems: 'center', justifyContent: 'center' },
  medallionInner: { width: 61, height: 61, borderRadius: 31, borderWidth: 1, alignItems: 'center', justifyContent: 'center' },
  cardCopy: { flex: 1, gap: 5 },
  cardTitle: { fontSize: 17, fontWeight: '700' },
  criterion: { fontSize: 13, lineHeight: 18 },
  status: { fontSize: 11, fontWeight: '700', letterSpacing: 0.7, marginTop: 3 },
  track: { height: 4, borderRadius: 2, overflow: 'hidden', marginTop: 3 },
  fill: { height: 4, borderRadius: 2 },
  note: { fontSize: 12, lineHeight: 18 },
});
