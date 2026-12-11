import { StyleSheet, Text, View } from 'react-native';

import { palette, ramps } from '@/core/theme';
import { TEAM_MEMBERS } from '@/core/team-members';

/** One quiet line under every screen naming the students who built the app. */
export function TeamFooter() {
  const colors = palette.light;
  return (
    <View
      role="contentinfo"
      style={[styles.footer, { borderTopColor: ramps.neutral[200], backgroundColor: colors.bg }]}
    >
      <Text style={[styles.text, { color: ramps.neutral[600] }]}>
        Desarrollado por el Grupo 04: {TEAM_MEMBERS.join(' · ')}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  footer: {
    borderTopWidth: StyleSheet.hairlineWidth,
    paddingHorizontal: 16,
    paddingVertical: 8,
  },
  text: { fontSize: 12, textAlign: 'center' },
});
