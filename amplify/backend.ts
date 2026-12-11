import { defineBackend } from '@aws-amplify/backend';
import { auth } from './auth/resource';
import { data } from './data/resource';
import { storage } from './storage/resource';
import { sceneCheck } from './functions/scene-check/resource';

// Shoreprint backend: story drafts (data), creator sign-in (auth),
// versioned imagery layers (storage), and the tide-check recomputation (Lambda).
// Status: resource definitions for the saved-story backend. The public judging
// build runs standalone from versioned data.json; story sharing in the judging
// build uses URL-hash links. Do not claim live backend behaviour until deployed
// and verified end to end.
defineBackend({ auth, data, storage, sceneCheck });
