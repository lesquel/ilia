import { BookOpen, Code2, FlaskConical, Plus } from 'lucide-react-native';
import { useState } from 'react';
import { Modal, Platform, Pressable, StyleSheet, Text, View } from 'react-native';

import { useTheme } from '@/core/theme';
import { Icon } from '@/core/ui/icon';
import { codeModuleUrl, officialCodeModule } from '@/features/auth/data/code-module-access';
import { CodeModuleButton } from '@/features/auth/presentation/code-module-button';
import { ActivityComposer } from '@/features/instructor/presentation/activity-composer';
import { OutlineButton, SubCard } from '@/features/instructor/presentation/ui';

export function CourseContentComposer({ courseId, moduleId, onLesson }: {
  courseId: string; moduleId: string; onLesson: () => void;
}) {
  const theme = useTheme();
  const [choosing, setChoosing] = useState(false);
  const [mode, setMode] = useState<'practice' | 'code' | null>(null);
  if (mode === 'practice') {
    return <ActivityComposer courseId={courseId} moduleId={moduleId} initiallyOpen onClose={() => setMode(null)} />;
  }
  if (mode === 'code') {
    return <SubCard title="Nueva tarea de código">
      <Text style={{ color: theme.colors.text, lineHeight: 22 }}>
        Configura la consigna, el lenguaje, la fecha y de 1 a 5 intentos. Este curso ya estará seleccionado.
      </Text>
      {Platform.OS === 'web' && officialCodeModule && codeModuleUrl
        ? <CodeModuleButton courseId={courseId} createTask label="Crear tarea de código" />
        : <Text style={{ color: theme.colors.neutral[700] }}>El acceso a ejercicios de código todavía no está habilitado en esta versión.</Text>}
      <OutlineButton label="Volver a las opciones" onPress={() => { setMode(null); setChoosing(true); }} />
    </SubCard>;
  }
  const options = [
    { key: 'lesson', icon: BookOpen, title: 'Lección', hint: 'Explicaciones, texto y material de aprendizaje.' },
    { key: 'practice', icon: FlaskConical, title: 'Práctica', hint: 'Actividad de prompts y resultados con rúbrica.' },
    { key: 'code', icon: Code2, title: 'Tarea de código', hint: 'Solución programada, intentos e historial de entregas.' },
  ] as const;
  return <>
    <OutlineButton glyph={Plus} label="Agregar contenido" onPress={() => setChoosing(true)} />
    <Modal visible={choosing} transparent animationType="fade" onRequestClose={() => setChoosing(false)}>
      <View style={styles.backdrop}>
        <View accessibilityViewIsModal style={[styles.dialog, { backgroundColor: theme.colors.bg, borderRadius: theme.radius.md }]}>
          <Text accessibilityRole="header" style={[styles.title, { color: theme.colors.text }]}>¿Qué quieres agregar?</Text>
          {options.map((option) => <Pressable key={option.key} accessibilityRole="button"
            accessibilityLabel={`Agregar ${option.title.toLowerCase()}`}
            style={[styles.option, { borderColor: theme.colors.divider, borderRadius: theme.radius.md }]}
            onPress={() => {
              setChoosing(false);
              if (option.key === 'lesson') onLesson();
              else setMode(option.key);
            }}>
            <Icon glyph={option.icon} size={24} color={theme.colors.accentButton} />
            <View style={styles.copy}><Text style={[styles.optionTitle, { color: theme.colors.text }]}>{option.title}</Text>
              <Text style={{ color: theme.colors.neutral[700], lineHeight: 20 }}>{option.hint}</Text></View>
          </Pressable>)}
          <OutlineButton label="Cancelar" onPress={() => setChoosing(false)} />
        </View>
      </View>
    </Modal>
  </>;
}

const styles = StyleSheet.create({
  backdrop: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: 20, backgroundColor: 'rgba(0,0,0,.4)' },
  dialog: { width: '100%', maxWidth: 520, padding: 22, gap: 14 },
  title: { fontSize: 22, fontWeight: '700' },
  option: { borderWidth: 1, padding: 14, flexDirection: 'row', alignItems: 'center', gap: 14, minHeight: 78 },
  copy: { flex: 1, gap: 4 },
  optionTitle: { fontSize: 16, fontWeight: '700' },
});
