import { describe, expect, it } from 'vitest'
import {
    canManageApp,
    hasDraftPreview,
    ownerBadgeOf,
    ownerUserIdOf,
} from '@modules/apps/config/appManagement'

const OWNER_ID = '9b0c6a4e-0000-4000-8000-000000000001'
const users = [
    { id: OWNER_ID, name: 'Ana' },
    { id: '9b0c6a4e-0000-4000-8000-000000000002', name: 'Bruno' },
]

/**
 * Mirrors company *.test.mjs coverage privately (does not live in olie-fronts).
 */
describe('appManagement (from olie-fronts sources)', () => {
    it('the owner manages the app when the Studio does not send manage (older Worker)', () => {
        expect(canManageApp({ owner: true })).toBe(true)
        expect(canManageApp({ owner: false })).toBe(false)
        expect(canManageApp({})).toBe(false)
    })

    it('manage decides when sent, even against owner', () => {
        expect(canManageApp({ owner: false, manage: true })).toBe(true)
        expect(canManageApp({ owner: true, manage: false })).toBe(false)
    })

    it('a manage that is not a boolean is ignored', () => {
        for (const manage of ['true', 1, null, {}]) {
            expect(canManageApp({ owner: false, manage }), `manage: ${String(manage)}`).toBe(false)
            expect(canManageApp({ owner: true, manage }), `manage: ${String(manage)}`).toBe(true)
        }
    })

    it('the draft preview needs a draft and management', () => {
        expect(hasDraftPreview({ owner: false, manage: true, draft: true })).toBe(true)
        expect(hasDraftPreview({ owner: true, draft: true })).toBe(true)
        expect(hasDraftPreview({ owner: false, manage: true, draft: false })).toBe(false)
        expect(hasDraftPreview({ owner: false, manage: false, draft: true })).toBe(false)
        expect(hasDraftPreview({ owner: false, draft: true })).toBe(false)
    })

    it('owner badge helpers', () => {
        expect(ownerUserIdOf({ owner_user_id: OWNER_ID })).toBe(OWNER_ID)
        expect(ownerBadgeOf({ owner: true, manage: true, owner_user_id: OWNER_ID }, users)).toEqual({
            kind: 'self',
        })
        expect(ownerBadgeOf({ owner: false, manage: true, owner_user_id: OWNER_ID }, users)).toEqual({
            kind: 'owner',
            name: 'Ana',
        })
    })
})
