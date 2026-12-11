import { defineStorage } from '@aws-amplify/backend';
export const storage = defineStorage({
  name: 'shoreprintLayers',
  access: (allow) => ({ 'scenes/*': [allow.guest.to(['read']), allow.authenticated.to(['read', 'write'])] }),
});
