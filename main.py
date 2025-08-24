import great_expectations as gx


def connect_to_oracle():
    context = gx.get_context()
    datasource_name = "oracle_free_container"
    connection_string = "oracle+oracledb://SYS:password1@localhost:1521/FREE?mode=SYSDBA"
    data_source = context.data_sources.add_sql(name=datasource_name, connection_string=connection_string)
    data_asset = data_source.add_table_asset(name="MY_TABLE_ASSET", table_name="GX_PLAYGROUND")

    # verify connectivity to the data source
    print(context.data_sources.get(datasource_name))
    return context, data_asset


def main():
    context, data_asset = connect_to_oracle()
    full_table_batch_definition = data_asset.add_batch_definition_whole_table(
        name="FULL_TABLE"
    )
    data_asset.add_batch_definition()

    # Create expectation suite
    suite = context.suites.add(
        gx.core.expectation_suite.ExpectationSuite(name="expectations")
    )

    # Add expectations
    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="passenger_count", min_value=1, max_value=6
        )
    )
    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToBeBetween(column="fare_amount", min_value=0)
    )

    # Create validation definition
    validation_definition = context.validation_definitions.add(
        gx.core.validation_definition.ValidationDefinition(
            name="validation definition",
            data=full_table_batch_definition,
            suite=suite,
        )
    )

    # Create and run a Checkpoint to validate the data based on the supplied Validation Definition.
    # .describe() is a convenience method to view a summary of the Checkpoint results.
    checkpoint = context.checkpoints.add(
        gx.checkpoint.checkpoint.Checkpoint(
            name="checkpoint", validation_definitions=[validation_definition]
        )
    )

    # Executes the validation
    validation_result = checkpoint.run()
    print(validation_result.describe())


if __name__ == '__main__':
    main()
