import { defineFunction } from '@aws-amplify/backend';
export const sceneCheck = defineFunction({ name: 'scene-check', entry: './handler.ts', timeoutSeconds: 30, memoryMB: 512 });
