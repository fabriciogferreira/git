export const fireCalls: unknown[] = []

const Swal = {
    fire(...args: unknown[]) {
        fireCalls.push(args[0])
        return Promise.resolve({ isConfirmed: true })
    },
}

export default Swal
