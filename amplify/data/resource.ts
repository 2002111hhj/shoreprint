import { type ClientSchema, a, defineData } from '@aws-amplify/backend';
const schema = a.schema({
  Story: a.model({
    title: a.string().required(),
    caption: a.string().required(),
    beforeSceneId: a.string().required(),
    afterSceneId: a.string().required(),
    tideBefore: a.float().required(),
    tideAfter: a.float().required(),
    r4ChangePp: a.float().required(),
    controlChangePp: a.float().required(),
    provenance: a.json().required(),
    published: a.boolean().default(false),
  }).authorization((allow) => [allow.owner(), allow.publicApiKey().to(['read'])]),
});
export type Schema = ClientSchema<typeof schema>;
export const data = defineData({ schema, authorizationModes: { defaultAuthorizationMode: 'userPool', apiKeyAuthorizationMode: { expiresInDays: 90 } } });
