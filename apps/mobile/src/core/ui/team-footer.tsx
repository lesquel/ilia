import { StyleSheet, Text, View } from 'react-native';

import { palette, ramps } from '@/core/theme';
import { COURSE_PROFESSOR, TEAM_MEMBERS } from '@/core/team-members';

/** One quiet line under every screen naming the students who built the app. */
export function TeamFooter() {
  const colors = palette.light;
  return (
    <View
      role="contentinfo"
      style={[styles.footer, { borderTopColor: ramps.neutral[200], backgroundColor: colors.bg }]}
    >
      <Text style={[styles.text, { color: ramps.neutral[700] }]}>
        Desarrollado por el Grupo 01: {TEAM_MEMBERS.join(' · ')}
      </Text>
      <Text style={[styles.text, { color: ramps.neutral[700] }]}>
        Profesor: {COURSE_PROFESSOR}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  footer: {
    borderTopWidth: StyleSheet.hairlineWidth,
    paddingHorizontal: 16,
    paddingVertical: 14,
    gap: 4,
  },
  text: { fontSize: 15, lineHeight: 22, textAlign: 'center' },
});
