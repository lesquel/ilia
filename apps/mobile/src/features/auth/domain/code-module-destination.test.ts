import { describe, expect, it } from 'vitest';
import { codeModulePath } from './code-module-destination';

const courseId='11111111-1111-4111-8111-111111111111';
describe('Destinos internos del módulo de código',()=>{
  it('conserva el inicio y puede abrir un curso o crear su tarea',()=>{
    expect(codeModulePath()).toBe('/modulo');
    expect(codeModulePath({courseId})).toBe(`/modulo/cursos/${courseId}`);
    expect(codeModulePath({courseId,createTask:true})).toBe(`/instructor/tareas/nueva?curso=${courseId}`);
  });
  it('rechaza URLs y parámetros que pretendan redirigir a otro destino',()=>{
    for(const courseId of ['https://evil.test','../otro','id?redirect=evil']) {
      expect(()=>codeModulePath({courseId,createTask:true})).toThrow('curso');
    }
    expect(()=>codeModulePath({createTask:true})).toThrow('Selecciona');
  });
});
