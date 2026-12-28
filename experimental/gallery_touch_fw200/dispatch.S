/* ILCE-7C 2.00. Replay the displaced dispatcher prologue with the relocated
 * member-function table. The original tail selects direct vs virtual calls.
 * In particular both of Menu Touch Full's mouse handlers remain downstream. */
#include "firmware.h"
.syntax unified
.thumb
.text
.balign 4
.global gt_original
.hidden gt_original
.thumb_func
.type gt_original, %function
gt_original:
    push    {r4, r5, r7, lr}
    mov     r7, sp
    ldr     r4, [r1, #16]
    ldr     r3, gt_handlers
    add.w   r2, r3, r4, lsl #3
    ldr     r2, [r2, #4]
    ldr.w   pc, gt_resume
.size gt_original, .-gt_original

/* The physical-key worker has prepared a 24-byte record at fp+56. Observe
 * the calibrated touch only. Its queue ID, mask, timeout and payload are
 * preserved, including when a different input device reaches this site. */
.balign 4
.global gt_input
.hidden gt_input
.thumb_func
.type gt_input, %function
gt_input:
    str     r3, [sp]
    ldr     r0, [r7, #56]
    movs    r1, #1
    movt    r1, #0x0600
    cmp     r0, r1
    bne     1f
    push    {r4, lr}
    add.w   r0, r7, #56
    bl      gt_capture
    pop     {r4, lr}
1:
    mov     r0, r5
    ldr     r3, [r7, #12]
    add.w   r2, r7, #56
    movw    r1, #0x804c
    movt    r1, #0x007a
    str     r3, [sp, #4]
    movs    r3, #24
    ldr.w   pc, gt_input_resume
.size gt_input, .-gt_input

/* Only the event-20 case reaches this site. Unwind the original
 * PAS_TouchPosition frame before forwarding or ignoring this action.
 * Neither the input queue nor the button state is changed here. */
.balign 4
.global gt_double_case
.hidden gt_double_case
.thumb_func
.type gt_double_case, %function
gt_double_case:
    mov     r0, r4
    ldr     r1, [r4, #0x5c0]
    mov     r2, r5
    pop     {r4, r5, r6, r7, r8, lr}
    b.w     gt_double
.size gt_double_case, .-gt_double_case

/* ViewZoomPb already owns a non-null list (r8) and mode (r5).
 * r6 is Sony's optional explicit rate. Rejoin before its original test. */
.balign 4
.global gt_zoom_init
.hidden gt_zoom_init
.thumb_func
.type gt_zoom_init, %function
gt_zoom_init:
    mov     r0, r4
    mov     r1, r8
    mov     r2, r5
    mov     r3, r6
    bl      gt_initial
    ldr.w   pc, gt_zoom_resume
.size gt_zoom_init, .-gt_zoom_init

/* InfraTp has converted the point to LCD pixels. Read it before
 * duplicate releases are discarded. Restore the exact semaphore call
 * and slot, including paths unrelated to the gallery. */
.balign 4
.global gt_panel
.hidden gt_panel
.thumb_func
.type gt_panel, %function
gt_panel:
    push    {r0, r1, r2, r3, ip, lr}
    mov     r0, r4
    add.w   r1, r7, #64
    bl      gt_panel_sample
    pop     {r0, r1, r2, r3, ip, lr}
    ldr     r3, [r7, #76]
    mov.w   r1, #-1
    movw    r0, #0x80cf
    movt    r0, #0x007b
    and.w   r3, r3, #15
    str     r3, [r7, #100]
    ldr.w   pc, gt_panel_resume
.size gt_panel, .-gt_panel

/* Sony has finished the magnification calculation. Only the local
 * 18-byte scale record is used here. Replay the original argument
 * copies exactly before the native clipping and rendering path. */
.balign 4
.global gt_scale
.hidden gt_scale
.thumb_func
.type gt_scale, %function
gt_scale:
    push    {ip, lr}
    add.w   r0, r7, #0x84
    ldrb    r1, [r7, #0xab]
    ldrb    r2, [r7, #0xaa]
    bl      gt_apply_scale
    pop     {ip, lr}
    ldrh    r3, [r7, #0x8e]
    str     r3, [r7, #0x18]
    ldm     r5!, {r0, r1, r2, r3}
    stm     r6!, {r0, r1, r2, r3}
    ldm     r5!, {r0, r1, r2, r3}
    stm     r6!, {r0, r1, r2, r3}
    ldr.w   pc, gt_scale_resume
.size gt_scale, .-gt_scale

.macro resolved_word name, value=0
    .balign 4
    .global \name
    .hidden \name
    .type \name, %object
\name:
    .word \value
    .size \name, 4
.endm
/* These are literals for RLC1. Every word must resolve before activation. */
resolved_word gt_handlers, (GT_REF_OBJ + GT_MOUSE_HANDLERS)
resolved_word gt_resume, (GT_REF_OBJ + GT_DISPATCH + 17)
resolved_word gt_obj, GT_REF_OBJ
resolved_word gt_view, GT_REF_VIEW
resolved_word gt_input_resume, (GT_REF_OBJ + GT_CALIBRATED + 17)
resolved_word gt_zoom_resume, (GT_REF_VIEW + GT_ZOOM_INIT + 13)
resolved_word gt_panel_resume, (GT_REF_OBJ + GT_PANEL_SAMPLE + 15)
resolved_word gt_scale_resume, (GT_REF_OBJ + GT_ZOOM_SCALE + 15)
.section .note.GNU-stack,"",%progbits
