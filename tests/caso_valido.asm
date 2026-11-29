.data
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
__noret_promedio: .asciiz "[ERROR DE EJECUCION] La funcion 'promedio' termino sin retornar un valor"
__noret_aprobado: .asciiz "[ERROR DE EJECUCION] La funcion 'aprobado' termino sin retornar un valor"
str1: .asciiz "Nota 1:"
str2: .asciiz "Nota 2:"
str3: .asciiz "Nota 3:"
str4: .asciiz "Promedio:"
str5: .asciiz "Estado: Aprobado"
str6: .asciiz "Estado: Reprobado"

.text
.globl main
main:
    li $t0, -8
    and $sp, $sp, $t0          # alinea la pila a 8 bytes (para los double)
    move $fp, $sp
    # call main, 0
    jal f_main
    # halt
    li $v0, 10
    syscall
    # func promedio(n1, n2, n3):
f_promedio:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -32
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t1 = n1
    lw $t0, 32($fp)
    sw $t0, -8($fp)
    # t2 = t1 + n2
    lw $t0, -8($fp)
    lw $t1, 24($fp)
    add $t0, $t0, $t1
    sw $t0, -16($fp)
    # t3 = t2 + n3
    lw $t0, -16($fp)
    lw $t1, 16($fp)
    add $t0, $t0, $t1
    sw $t0, -24($fp)
    # t4 = t3 / 3
    lw $t0, -24($fp)
    li $t1, 3
    beq $t1, $zero, __err_div
    div $t0, $t1
    mflo $t0
    sw $t0, -32($fp)
    # return t4
    lw $v0, -32($fp)
    j __ret_promedio
    # end_func
    la $a0, __noret_promedio
    j __error
__ret_promedio:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func aprobado(nota):
f_aprobado:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -16
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t5 = nota
    lw $t0, 16($fp)
    sw $t0, -8($fp)
    # t6 = t5 >= 6
    lw $t0, -8($fp)
    li $t1, 6
    sge $t0, $t0, $t1
    sw $t0, -16($fp)
    # if_false t6 goto L1
    lw $t0, -16($fp)
    beq $t0, $zero, L1
    # return 1
    li $v0, 1
    j __ret_aprobado
    # L1:
L1:
    # return 0
    li $v0, 0
    j __ret_aprobado
    # end_func
    la $a0, __noret_aprobado
    j __error
__ret_aprobado:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func main():
f_main:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -112
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # nota1 = 8
    li $t0, 8
    sw $t0, -8($fp)
    # nota2 = 9
    li $t0, 9
    sw $t0, -16($fp)
    # nota3 = 7
    li $t0, 7
    sw $t0, -24($fp)
    # t7 = nota1
    lw $t0, -8($fp)
    sw $t0, -40($fp)
    # t8 = nota2
    lw $t0, -16($fp)
    sw $t0, -48($fp)
    # t9 = nota3
    lw $t0, -24($fp)
    sw $t0, -56($fp)
    # param t7
    addi $sp, $sp, -8
    lw $t0, -40($fp)
    sw $t0, 0($sp)
    # param t8
    addi $sp, $sp, -8
    lw $t0, -48($fp)
    sw $t0, 0($sp)
    # param t9
    addi $sp, $sp, -8
    lw $t0, -56($fp)
    sw $t0, 0($sp)
    # t10 = call promedio, 3
    jal f_promedio
    addi $sp, $sp, 24           # saca los argumentos
    sw $v0, -64($fp)
    # prom = t10
    lw $t0, -64($fp)
    sw $t0, -32($fp)
    # t11 = nota1
    lw $t0, -8($fp)
    sw $t0, -72($fp)
    # param "Nota 1:"
    addi $sp, $sp, -8
    la $t0, str1
    sw $t0, 0($sp)
    # param t11
    addi $sp, $sp, -8
    lw $t0, -72($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # t12 = nota2
    lw $t0, -16($fp)
    sw $t0, -80($fp)
    # param "Nota 2:"
    addi $sp, $sp, -8
    la $t0, str2
    sw $t0, 0($sp)
    # param t12
    addi $sp, $sp, -8
    lw $t0, -80($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # t13 = nota3
    lw $t0, -24($fp)
    sw $t0, -88($fp)
    # param "Nota 3:"
    addi $sp, $sp, -8
    la $t0, str3
    sw $t0, 0($sp)
    # param t13
    addi $sp, $sp, -8
    lw $t0, -88($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # t14 = prom
    lw $t0, -32($fp)
    sw $t0, -96($fp)
    # param "Promedio:"
    addi $sp, $sp, -8
    la $t0, str4
    sw $t0, 0($sp)
    # param t14
    addi $sp, $sp, -8
    lw $t0, -96($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 16           # saca los argumentos
    # t15 = prom
    lw $t0, -32($fp)
    sw $t0, -104($fp)
    # param t15
    addi $sp, $sp, -8
    lw $t0, -104($fp)
    sw $t0, 0($sp)
    # t16 = call aprobado, 1
    jal f_aprobado
    addi $sp, $sp, 8           # saca los argumentos
    sw $v0, -112($fp)
    # if_false t16 goto L2
    lw $t0, -112($fp)
    beq $t0, $zero, L2
    # param "Estado: Aprobado"
    addi $sp, $sp, -8
    la $t0, str5
    sw $t0, 0($sp)
    # call imprimir, 1
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 8           # saca los argumentos
    # goto L3
    j L3
    # L2:
L2:
    # param "Estado: Reprobado"
    addi $sp, $sp, -8
    la $t0, str6
    sw $t0, 0($sp)
    # call imprimir, 1
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 8           # saca los argumentos
    # L3:
L3:
    # end_func
__ret_main:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra

# ======================= RUNTIME =======================
# __concat: $a0 = s1, $a1 = s2  ->  $v0 = nueva cadena s1 + s2 (memoria con sbrk)
__concat:
    move $t4, $a0
    move $t5, $a1
    li $t6, 0
    move $t0, $t4
__cc_len1:
    lb $t1, 0($t0)
    beqz $t1, __cc_len2s
    addi $t6, $t6, 1
    addi $t0, $t0, 1
    j __cc_len1
__cc_len2s:
    move $t0, $t5
__cc_len2:
    lb $t1, 0($t0)
    beqz $t1, __cc_alloc
    addi $t6, $t6, 1
    addi $t0, $t0, 1
    j __cc_len2
__cc_alloc:
    addi $a0, $t6, 1
    li $v0, 9
    syscall
    move $t7, $v0
    move $t0, $v0
__cc_cp1:
    lb $t1, 0($t4)
    beqz $t1, __cc_cp2
    sb $t1, 0($t0)
    addi $t0, $t0, 1
    addi $t4, $t4, 1
    j __cc_cp1
__cc_cp2:
    lb $t1, 0($t5)
    sb $t1, 0($t0)
    beqz $t1, __cc_done
    addi $t0, $t0, 1
    addi $t5, $t5, 1
    j __cc_cp2
__cc_done:
    move $v0, $t7
    jr $ra

# __strequal: $a0, $a1  ->  $v0 = 1 si son iguales, 0 si no
__strequal:
    lb $t0, 0($a0)
    lb $t1, 0($a1)
    bne $t0, $t1, __se_no
    beqz $t0, __se_yes
    addi $a0, $a0, 1
    addi $a1, $a1, 1
    j __strequal
__se_yes:
    li $v0, 1
    jr $ra
__se_no:
    li $v0, 0
    jr $ra

# Errores de ejecución: imprimen el mensaje y terminan el programa.
__err_div:
    la $a0, __err_div_msg
    j __error
__err_stack:
    la $a0, __err_stack_msg
    j __error
__error:
    li $v0, 4
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $v0, 10
    syscall
