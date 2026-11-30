import { StyleSheet, View } from 'react-native';

import { useTheme } from '@/core/theme';
import { Bone, BoneCard, Skeleton } from '@/core/ui/skeleton';

const COURSES = 2;
const FORUMS_PER_COURSE = 2;

/**
 * The learner's forums before they arrive: section heading, course cards,
 * and full-width module links, matching the loaded layout.
 */
export function CommunityScreenSkeleton() {
  const theme = useTheme();

  return (
    <Skeleton label="Buscando tus foros">
      <View style={styles.section}>
        <Bone width="40%" height={18} />
        <Bone width={70} height={13} />
        <View style={styles.list}>
          {Array.from({ length: COURSES }, (_, index) => (
            <BoneCard key={index} style={styles.course}>
              <View style={styles.courseHeading}>
                <Bone width={40} height={40} />
                <View style={styles.copy}>
                  <Bone width="60%" height={17} />
                  <Bone width="90%" height={14} />
                </View>
              </View>
              <View style={styles.modules}>
                {Array.from({ length: FORUMS_PER_COURSE }, (_, forum) => (
                  <View key={forum} style={[styles.module, { borderColor: theme.colors.divider }]}>
                    <View style={styles.moduleCopy}><Bone width="55%" height={15} /><Bone width={90} height={13} /></View>
                    <Bone width={14} height={14} />
                  </View>
                ))}
              </View>
            </BoneCard>
          ))}
        </View>
      </View>
    </Skeleton>
  );
}

const styles = StyleSheet.create({
  section: { gap: 8 },
  list: { gap: 16, marginTop: 8 },
  course: { gap: 24, padding: 24 },
  courseHeading: { flexDirection: 'row', alignItems: 'flex-start', gap: 16 },
  copy: { flex: 1, gap: 7 },
  modules: { gap: 8 },
  module: {
    minHeight: 68,
    borderWidth: 1,
    borderRadius: 12,
    paddingHorizontal: 16,
    paddingVertical: 12,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    gap: 12,
  },
  moduleCopy: { flex: 1, gap: 5 },
});
