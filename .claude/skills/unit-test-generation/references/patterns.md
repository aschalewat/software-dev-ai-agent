# Unit test patterns (Java 17 / JUnit 5 / Mockito)

```java
@ExtendWith(MockitoExtension.class)
class OrderServiceTest {
    @Mock OrderRepository repository;
    @Mock Clock clock;
    @InjectMocks OrderService service;

    @Test
    void cancel_rejectsShippedOrder() {
        var order = anOrder().withStatus(SHIPPED).build();
        when(repository.findById(order.id())).thenReturn(Optional.of(order));

        assertThatThrownBy(() -> service.cancel(order.id()))
            .isInstanceOf(IllegalStateException.class)
            .hasMessageContaining("SHIPPED");
        verify(repository, never()).save(any());
    }

    @ParameterizedTest
    @CsvSource({"0,false", "1,true", "999,true", "1000,false"})
    void quantityBoundary(int qty, boolean valid) {
        assertThat(OrderLine.isValidQuantity(qty)).isEqualTo(valid);
    }
}
```

Rules: AAA, one behaviour per test, `method_expectedBehaviour_whenCondition` or descriptive sentence, builders for fixtures, inject `Clock`/random sources, verify interactions only when they are the behaviour, never assert on logs/private state.
Python: pytest + fixtures + `pytest.mark.parametrize`; JS/TS: Jest/Vitest with `describe/it`, fake timers.
